#!/usr/bin/env python3
"""
Marca como autoplay (is_autoplay = 1) las reproducciones existentes usando bot.log.

Cómo funciona:
1. Lee el log y detecta el origen de cada canción que empezó a sonar:
   - "[PLAYBACK] Reproduciendo: 'X' (autoplay|request de ...)"  (desde abr 2026)
   - "Autoplay: Encontrada cancion relacionada: X" + "Confirmed: Audio is playing for: X"  (formato anterior)
2. Cada "Reproducción registrada: X por ..." corresponde a un INSERT en plays
   con el mismo segundo; se empata con la BD por hora y título.
3. Marca con is_autoplay = 1 las que vinieron del autoplay y recalcula las rachas
   sin contar autoplay.

Por defecto solo muestra el resumen (no modifica nada). Para aplicar usa --apply,
que crea un backup de la BD antes de escribir.

Uso (con el bot detenido):
    python tools/backfill_autoplay.py
    python tools/backfill_autoplay.py --apply
    python tools/backfill_autoplay.py --db C:\\ruta\\stats.db --log C:\\ruta\\bot.log --apply
"""

import argparse
import os
import re
import sqlite3
import sys
from datetime import datetime, timedelta

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB = os.path.join(PROJECT_ROOT, 'data', 'stats.db')
DEFAULT_LOG = os.path.join(PROJECT_ROOT, 'data', 'bot.log')
BACKUP_DIR_NAME = 'backups'

# Respetar la opción del bot para rachas (si no se puede leer, excluir autoplay)
sys.path.insert(0, PROJECT_ROOT)
try:
    from core.config import WRAPPED_INCLUDE_AUTOPLAY
except ImportError:
    WRAPPED_INCLUDE_AUTOPLAY = False

# Ventanas de tiempo para empatar eventos
PENDING_AUTOPLAY_MAX_SECONDS = 180   # "Encontrada" → inicio de reproducción
MATCH_SECONDS_BEFORE = 3             # played_at se calcula justo antes del log
MATCH_SECONDS_AFTER = 1

TS = r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}),\d+ - \w+ - '
RE_FOUND = re.compile(TS + r'Autoplay: Encontrada cancion relacionada: (.*)$')
RE_PLAYBACK = re.compile(TS + r"\[PLAYBACK\] Reproduciendo: '(.*)' \((autoplay|request de .*?)\) en .*$")
RE_CONFIRMED = re.compile(TS + r'Confirmed: Audio is playing for: (.*)$')
RE_LOOPING = re.compile(TS + r'Looping song: (.*)$')
RE_RECORDED = re.compile(TS + r'Reproducción registrada: (.*) para \d+ oyentes$')


def parse_ts(s: str) -> datetime:
    return datetime.strptime(s, '%Y-%m-%d %H:%M:%S')


def parse_log(path: str):
    """
    Devuelve lista de (timestamp, title, is_autoplay) por cada reproducción registrada
    cuyo origen se pudo determinar, y el número de registradas sin origen conocido.
    """
    pending_autoplay = {}  # title -> ts de "Encontrada"
    origin = {}            # title -> is_autoplay de su último inicio
    looping = set()        # títulos cuyo siguiente inicio es un loop
    results = []
    unknown = 0

    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.rstrip('\n')

            m = RE_FOUND.match(line)
            if m:
                pending_autoplay[m[2]] = parse_ts(m[1])
                continue

            m = RE_LOOPING.match(line)
            if m:
                looping.add(m[2])
                continue

            m = RE_PLAYBACK.match(line)
            if m:
                title = m[2]
                if title in looping and title in origin:
                    looping.discard(title)  # un loop conserva el origen de la canción
                else:
                    origin[title] = (m[3] == 'autoplay')
                continue

            m = RE_CONFIRMED.match(line)
            if m:
                ts, title = parse_ts(m[1]), m[2]
                if title in looping and title in origin:
                    looping.discard(title)
                else:
                    found_at = pending_autoplay.get(title)
                    origin[title] = bool(
                        found_at and (ts - found_at).total_seconds() <= PENDING_AUTOPLAY_MAX_SECONDS
                    )
                continue

            m = RE_RECORDED.match(line)
            if m:
                ts, rest = parse_ts(m[1]), m[2]
                # rest = "<título> por <artista>"; el título puede contener " por "
                title = next((t for t in sorted(origin, key=len, reverse=True)
                              if rest.startswith(t + ' por ')), None)
                if title is None:
                    unknown += 1
                    continue
                results.append((ts, title, origin[title]))

    return results, unknown


def ensure_column(conn: sqlite3.Connection):
    cols = {row[1] for row in conn.execute('PRAGMA table_xinfo(plays)')}
    if 'is_autoplay' not in cols:
        conn.execute('ALTER TABLE plays ADD COLUMN is_autoplay INTEGER NOT NULL DEFAULT 0')
        print('   ➕ Columna is_autoplay agregada a plays')


def match_plays(conn: sqlite3.Connection, events):
    """Empata eventos del log con plays. Devuelve (ids_autoplay, stats)."""
    stats = {'matched': 0, 'autoplay': 0, 'not_found': 0, 'ambiguous': 0}
    used = set()
    autoplay_ids = []

    for ts, title, is_auto in events:
        rows = conn.execute('''
            SELECT p.id FROM plays p
            JOIN tracks t ON t.id = p.track_id
            WHERE p.played_at BETWEEN ? AND ? AND t.title = ?
        ''', (
            (ts - timedelta(seconds=MATCH_SECONDS_BEFORE)).strftime('%Y-%m-%d %H:%M:%S'),
            (ts + timedelta(seconds=MATCH_SECONDS_AFTER)).strftime('%Y-%m-%d %H:%M:%S'),
            title
        )).fetchall()
        ids = [r[0] for r in rows if r[0] not in used]

        if not ids:
            stats['not_found'] += 1
        elif len(ids) > 1:
            stats['ambiguous'] += 1
        else:
            used.add(ids[0])
            stats['matched'] += 1
            if is_auto:
                stats['autoplay'] += 1
                autoplay_ids.append(ids[0])

    return autoplay_ids, stats


def backup_database(db_path: str) -> str:
    backup_dir = os.path.join(os.path.dirname(db_path), BACKUP_DIR_NAME)
    os.makedirs(backup_dir, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(backup_dir, f'before_autoplay_backfill_{stamp}.db')

    src = sqlite3.connect(db_path)
    dst = sqlite3.connect(backup_path)
    src.backup(dst)  # copia consistente aunque haya journal/WAL
    dst.close()
    src.close()
    return backup_path


def recalculate_streaks(conn: sqlite3.Connection) -> int:
    """Recalcula user_streaks; excluye autoplay salvo que WRAPPED_INCLUDE_AUTOPLAY esté activado."""
    today = datetime.now().date()
    autoplay_filter = '' if WRAPPED_INCLUDE_AUTOPLAY else 'AND is_autoplay = 0'

    pairs = conn.execute('SELECT DISTINCT user_id, guild_id FROM user_streaks').fetchall()
    pairs = set(pairs) | set(conn.execute(
        f'SELECT DISTINCT requester_id, guild_id FROM plays WHERE 1 = 1 {autoplay_filter}').fetchall())

    for user_id, guild_id in pairs:
        dates = [datetime.strptime(r[0], '%Y-%m-%d').date() for r in conn.execute(f'''
            SELECT DISTINCT date_key FROM plays
            WHERE requester_id = ? AND guild_id = ? {autoplay_filter}
            ORDER BY date_key
        ''', (user_id, guild_id))]

        if not dates:
            longest = current = 0
            last = start = None
        else:
            longest = run = 1
            for prev, cur in zip(dates, dates[1:]):
                run = run + 1 if (cur - prev).days == 1 else 1
                longest = max(longest, run)
            # Racha actual: run final si el último día fue hoy o ayer
            current = run if (today - dates[-1]).days <= 1 else 0
            last = dates[-1].strftime('%Y-%m-%d')
            start = dates[-current].strftime('%Y-%m-%d') if current else None

        conn.execute('''
            INSERT INTO user_streaks (user_id, guild_id, current_streak, longest_streak,
                                      last_listen_date, streak_start_date)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, guild_id) DO UPDATE SET
                current_streak = excluded.current_streak,
                longest_streak = excluded.longest_streak,
                last_listen_date = excluded.last_listen_date,
                streak_start_date = excluded.streak_start_date
        ''', (user_id, guild_id, current, longest, last, start))

    return len(pairs)


def main():
    parser = argparse.ArgumentParser(description='Marca reproducciones de autoplay usando bot.log')
    parser.add_argument('--db', default=DEFAULT_DB, help=f'Ruta a stats.db (default: {DEFAULT_DB})')
    parser.add_argument('--log', action='append', help=f'Ruta a bot.log; se puede repetir (default: {DEFAULT_LOG})')
    parser.add_argument('--apply', action='store_true', help='Aplicar cambios (crea backup antes)')
    parser.add_argument('--yes', action='store_true', help='No pedir confirmación al aplicar')
    args = parser.parse_args()
    logs = args.log or [DEFAULT_LOG]

    print('\n' + '=' * 60)
    print('📻 RECLASIFICACIÓN DE REPRODUCCIONES DE AUTOPLAY')
    print('=' * 60 + '\n')
    print(f'📁 Base de datos: {args.db}')
    for log in logs:
        print(f'📄 Log: {log}')
    print(f"⚙️  Modo: {'APLICAR' if args.apply else 'solo resumen (sin cambios)'}\n")

    for path in [args.db] + logs:
        if not os.path.exists(path):
            print(f'❌ ERROR: No se encontró: {path}')
            sys.exit(1)

    events, unknown = [], 0
    for log in logs:
        e, u = parse_log(log)
        events.extend(e)
        unknown += u
    events.sort()

    # Trabajar en memoria para el resumen; solo se escribe al aplicar
    conn = sqlite3.connect(args.db)
    cols = {row[1] for row in conn.execute('PRAGMA table_xinfo(plays)')}
    already = 0
    if 'is_autoplay' in cols:
        already = conn.execute('SELECT COUNT(*) FROM plays WHERE is_autoplay = 1').fetchone()[0]
    total_plays, first, last = conn.execute(
        'SELECT COUNT(*), MIN(played_at), MAX(played_at) FROM plays').fetchone()

    autoplay_ids, stats = match_plays(conn, events)
    log_first = events[0][0].strftime('%Y-%m-%d') if events else '-'
    log_last = events[-1][0].strftime('%Y-%m-%d') if events else '-'

    print('📊 RESUMEN')
    print(f'   • Reproducciones en BD:            {total_plays}  ({first[:10]} → {last[:10]})')
    print(f'   • Ya marcadas como autoplay:       {already}')
    print(f'   • Registradas en log con origen:   {len(events)}  ({log_first} → {log_last})')
    print(f'   • Registradas en log sin origen:   {unknown}')
    print(f'   • Empatadas con la BD:             {stats["matched"]}')
    print(f'       - Autoplay (se marcarán):      {stats["autoplay"]}')
    print(f'       - Pedidas (sin cambio):        {stats["matched"] - stats["autoplay"]}')
    print(f'   • No encontradas en la BD:         {stats["not_found"]}')
    print(f'   • Ambiguas (se omiten):            {stats["ambiguous"]}')
    print(f'   • Sin información (quedan como pedidas): {total_plays - stats["matched"]}\n')

    if not args.apply:
        conn.close()
        print('ℹ️  No se modificó nada. Ejecuta con --apply para aplicar los cambios.\n')
        return

    if not args.yes:
        print('⚠️  Asegúrate de que el bot esté detenido antes de continuar.')
        confirm = input('¿Deseas aplicar los cambios? (si/no): ').strip().lower()
        if confirm not in ['si', 'sí', 's', 'yes', 'y']:
            conn.close()
            print('\n❌ Operación cancelada')
            return

    conn.close()
    backup_path = backup_database(args.db)
    print(f'\n💾 Backup creado: {backup_path}')

    conn = sqlite3.connect(args.db)
    try:
        ensure_column(conn)
        conn.executemany('UPDATE plays SET is_autoplay = 1 WHERE id = ?', [(i,) for i in autoplay_ids])
        print(f'   ✅ {len(autoplay_ids)} reproducciones marcadas como autoplay')
        n = recalculate_streaks(conn)
        modo = 'con autoplay' if WRAPPED_INCLUDE_AUTOPLAY else 'sin autoplay'
        print(f'   🔥 Rachas recalculadas ({modo}): {n} usuarios')
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f'\n❌ ERROR: {e}\n   No se aplicó ningún cambio. Backup intacto en: {backup_path}')
        sys.exit(1)
    finally:
        conn.close()

    print('\n✅ Listo. Para revertir, reemplaza stats.db con el backup.\n')


if __name__ == '__main__':
    main()
