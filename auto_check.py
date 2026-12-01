"""Automatic checks against completed downloads and durable month choices."""
import hashlib
import json
from datetime import timedelta

import pandas as pd

from core import CONTACT, today
from drive_archive import ArchiveError, build_snapshot, compare_snapshots
from web_session import settings_backup
from persistence import restore_history
from runtime_cache import relevant_archives, drive_objects


def previous_months(day, count=3):
    cursor = day.replace(day=1)
    result = []
    for _ in range(count):
        cursor = (cursor - timedelta(days=1)).replace(day=1)
        result.append(cursor.strftime('%Y-%m'))
    return sorted(result)


def inherit_settings(store, snapshots):
    # Compatibility helper: use the latest full settings, never union old removals.
    restore_history(store, snapshots, [])


def check_history(raw, name, store, snapshots, months, rate_provider=None, parsed=None):
    from core import load_workbook
    from settlement import resolved_months
    results = []
    parsed = parsed if parsed is not None else load_workbook(raw)
    records = parsed[1]
    resolved = resolved_months(records, store)
    ordered = sorted(snapshots, key=lambda s: s['created'], reverse=True)
    for month in months:
        month_snapshots = [s for s in ordered if month in s['months']]
        candidates = [s for s in month_snapshots if s.get('contact_field') == CONTACT]
        if not candidates:
            results.append({'month': month, 'missing': True, 'legacy_contact': bool(month_snapshots)}); continue
        by_contact = {}
        for snapshot in candidates:
            scope = snapshot.get('contacts')
            contacts = scope if scope is not None else {r['contact'] for r in snapshot['records'].values()}
            for contact in contacts:
                by_contact.setdefault(contact, snapshot)
        old_rows, row_dates = {}, {}
        for contact, snapshot in by_contact.items():
            for key, row in snapshot['records'].items():
                if row['contact'] == contact and snapshot['created'] > row_dates.get(key, ''):
                    old_rows[key] = row
                    row_dates[key] = snapshot['created']
        active_keys = {k for k,r in old_rows.items() if r['month'] == month}
        current_contacts = set(by_contact) | {r.contact for r in records if r.key in active_keys}
        unknown = sorted({r.contact for r in records if resolved[r.key] == month} - current_contacts)
        baseline = dict(candidates[0], months=[month], records=old_rows)
        try:
            current = build_snapshot(raw, name, store, [month], rate_provider=rate_provider,
                                     contacts=sorted(current_contacts), parsed=parsed)
            current['records'] = {k:r for k,r in current['records'].items()
                                  if r['contact'] in by_contact or k in active_keys}
            result = compare_snapshots(baseline, current, [month])
            results.append({'month': month, 'baseline': baseline, 'result': result,
                            'unknown_contacts': unknown})
        except (ValueError, ArchiveError) as exc:
            results.append({'month': month, 'error': str(exc)})
    return results


def show_auto_check(st, store, raw, name):
    from archive_ui import archive_client
    from ui_features import money_display
    st.session_state['history_ready'] = False
    st.subheader('Előző 3 hónap automatikus visszaellenőrzése')
    months = previous_months(today())
    st.caption('Vizsgált naptári hónapok: ' + ', '.join(months) +
               '. Hónaponként és fuvarszervezőnként a legutóbbi kész kimutatáshoz hasonlítunk.')
    try:
        client = archive_client(st)
        if client is None:
            st.info('Az automatikus ellenőrzéshez állítsd be a Drive-archívumot.'); return
        source_key = (client.folder_id, hashlib.sha256(raw).hexdigest(), CONTACT)
        refresh = st.button('Automatikus ellenőrzés frissítése', key='auto_check_refresh')
        if refresh or st.session_state.get('auto_history_source') != source_key:
            with st.spinner('Korábbi mentések és hónapbesorolások beolvasása…'):
                files = client.list_snapshots()
                files = relevant_archives(files, months)
                snapshots = drive_objects(st.session_state, client.folder_id, files,
                                          lambda f: client.load(f['id'])[0], 'drive_snapshot_cache', 12)
                events = drive_objects(st.session_state, client.folder_id, client.list_setting_events(),
                                       client.load_setting_event, 'drive_event_cache', 2000, newest_first=False)
                # A verified write can briefly lag in Drive's list index. Keep
                # its local copy until listed so a rerun cannot undo the choice.
                local = st.session_state.setdefault('confirmed_choice_events', {})
                listed = {e['id'] for e in events}
                for key in listed:
                    local.pop(key, None)
                if local:
                    from datetime import datetime
                    events = sorted(events + list(local.values()),
                                    key=lambda e: datetime.fromisoformat(e['created']).timestamp())
                restore_history(store, snapshots, events)
            st.session_state['auto_history_snapshots'] = snapshots
            st.session_state['auto_history_source'] = source_key
            st.session_state.pop('auto_history_result', None)
        st.session_state['history_ready'] = True
        snapshots = st.session_state['auto_history_snapshots']
        signature = (source_key, tuple(months), hashlib.sha256(settings_backup(store)).hexdigest())
        cached = st.session_state.get('auto_history_result')
        if cached is None or cached[0] != signature:
            with st.spinner('Korábbi hónapok összehasonlítása…'):
                bundle = st.session_state.get('source_bundle')
                parsed = bundle[1:] if bundle and bundle[0] == source_key[1] else None
                results = check_history(raw, name, store, snapshots, months, parsed=parsed)
            signature = (source_key, tuple(months), hashlib.sha256(settings_backup(store)).hexdigest())
            st.session_state['auto_history_result'] = (signature, results)
        results = st.session_state['auto_history_result'][1]
        changed = [r for r in results if r.get('result', {}).get('changes')]
        errors = [r for r in results if r.get('error')]
        # A legutóbbi hónap kész kimutatása az ellenőrzéskor jellemzően még nem készült el:
        # ennek hiánya csak tájékoztatás. (Régi mezős mentés vagy hiba továbbra is jelzés.)
        latest = months[-1]
        pending = [r for r in results if r['month'] == latest and r.get('missing') and not r.get('legacy_contact')]
        unavailable = [r for r in results if r not in pending and r not in errors and
                       (r.get('missing') or r.get('unknown_contacts'))]
        # Összefoglaló a lenyíló fejlécében; alapból csukva, csak valódi hibánál (eltérés, olvasási hiba) nyílik le.
        summary = []
        if changed:
            summary.append('Eltérés: ' + ', '.join(r['month'] for r in changed))
        if errors:
            summary.append('Hiba: ' + ', '.join(r['month'] for r in errors))
        if unavailable:
            summary.append('Nem teljesen ellenőrizhető: ' + ', '.join(r['month'] for r in unavailable))
        if pending:
            summary.append(latest + ': még nincs kimutatás')
        if not summary:
            summary.append('nincs eltérés')
        problem = bool(changed or errors)
        icon = (':material/error:' if problem else ':material/warning:' if unavailable
                else ':material/info:' if pending else ':material/check_circle:')
        with st.expander('Visszaellenőrzés · ' + ' · '.join(summary), expanded=problem, icon=icon):
            if changed or errors:
                st.error(' · '.join(x for x in summary if x.startswith(('Eltérés', 'Hiba'))))
            if unavailable:
                st.warning('Nem teljesen ellenőrizhető: ' + ', '.join(r['month'] for r in unavailable))
            if pending:
                st.info(latest + ': még nincs kész kimutatás – a hónap első Excel/PDF-letöltése adja az alapot.')
            if not (changed or errors or unavailable):
                checked = [r['month'] for r in results if r not in pending]
                if checked:
                    st.success('Nincs eltérés a mentett kész állapotokhoz képest: ' + ', '.join(checked) + '.')
            for item in results:
                month = item['month']
                if item.get('legacy_contact'):
                    st.write(month + ': a korábbi mentés a régi kapcsolattartómező alapján készült. Új alapot az adott hónap helyes kimutatásának letöltése ad.')
                elif item.get('missing'):
                    st.write(month + ': nincs korábbi kész kimutatás.')
                elif item.get('error'):
                    st.write(month + ': nem ellenőrizhető. ' + item['error'])
                else:
                    result = item['result']
                    if item.get('unknown_contacts'):
                        st.write(month + ': nincs kész mentés ezekhez a fuvarszervezőkhöz: ' + ', '.join(item['unknown_contacts']))
                    st.write(month + f": {len(result['changes'])} érintett fuvar; jutalékeltérés: " +
                             f"{result['difference']:,}".replace(',', ' ') + ' Ft')
                    if result['changes']:
                        st.dataframe(money_display(pd.DataFrame(result['changes'])), hide_index=True)
                        st.dataframe(pd.DataFrame(result['details']), hide_index=True)
                        st.dataframe(money_display(pd.DataFrame(result['monthly'])), hide_index=True)
            st.caption('A hiányzó fuvar szűkebb exportot is jelenthet. Az eltérés nem automatikus ráfizetés. '
                       'Új kész állapot az Excel vagy PDF letöltésekor mentődik.')
    except (ArchiveError, ValueError) as exc:
        st.error('Az automatikus visszaellenőrzés nem sikerült: ' + str(exc))
