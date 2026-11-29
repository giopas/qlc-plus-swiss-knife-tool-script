"""routes/stage_routes.py — Stage & Meshes tab (WORKPLAN Phase 2.5).

Edits a working copy of the open workspace's 3D stage (meshes, stage type
and size) with undo; 💾 returns a NEW workspace for a Save dialog and the
report is written next to wherever it is saved."""

import copy
import os
import re
import xml.etree.ElementTree as ET

from flask import Blueprint, Response, jsonify, request

from core import fixture_groups as fg, qxw_io, stage3d as s3, stage_layouts as sl
from routes.doctor_routes import _defs, _open_workspace

bp = Blueprint('stage', __name__, url_prefix='/api/stage')
_w: dict = {}            # {'key', 'root' (stripped copy), 'undo': [...], 'report'}
UNDO_LIMIT = 50


def _safe_err(exc: Exception) -> str:
    return re.sub(r'(/[\w/.\- ]+|[A-Za-z]:\\[\w\\.\- ]+)', '<path>', str(exc))


def _work():
    root, path, name = _open_workspace()
    if root is None:
        return None
    key = (id(root), path)
    if _w.get('key') != key:
        _w.clear()
        start = qxw_io.strip_ns(copy.deepcopy(root))
        _w.update({'key': key, 'orig': root, 'path': path, 'name': name, 'start': start,
                   'root': copy.deepcopy(start), 'undo': [], 'defs': _defs(path)})
    return _w


def _sync_groups(w, live) -> None:
    """Put the working copy's fixture groups into the show in progress (the
    group editor, 2.8): same ids, same place in <Engine>."""
    eng = next((c for c in live if c.tag.endswith('Engine')), None)
    src = w['root'].find('Engine')
    if eng is None or src is None:
        return
    olds = [c for c in eng if c.tag.endswith('FixtureGroup')]
    kids = list(eng)
    if olds:
        idx = kids.index(olds[0])
    else:
        fx = [i for i, c in enumerate(kids) if c.tag.endswith('Fixture')]
        idx = (fx[-1] + 1) if fx else 0
    for c in olds:
        eng.remove(c)
    for n, g in enumerate(src.findall('FixtureGroup')):
        eng.insert(idx + n, qxw_io.qualify_ns(copy.deepcopy(g)))


def _sync(w, undo: bool = False, groups: bool = False) -> None:
    """Put the working copy's 3D stage (<Engine><Monitor>) into the show in
    progress — every stage edit is part of the show at once (one step in its
    history while you keep editing the stage)."""
    from core import show, workspace
    live = workspace._state['qxw_root']
    steps = show._show.get('steps') or []
    if undo and steps and steps[-1].get('open') and steps[-1]['tool'] == 'stage':
        show.cancel_touch()
    else:
        workspace._show_touch('stage', 'fixture groups' if groups else 'stage edits')
    eng = next((c for c in live if c.tag.endswith('Engine')), None)
    src = w['root'].find('Engine')
    mon = src.find('Monitor') if src is not None else None
    if eng is None:
        return
    if groups or undo:
        _sync_groups(w, live)
    old = next((c for c in eng if c.tag.endswith('Monitor')), None)
    idx = list(eng).index(old) if old is not None else len(eng)
    if old is not None:
        eng.remove(old)
    if mon is not None:
        eng.insert(idx, qxw_io.qualify_ns(copy.deepcopy(mon)))
    workspace.reparse_after_vc_edit()


def _dirs():
    return s3.library_dirs()


def _state(w, **extra):
    r = w['root']
    orig = w['start']
    ms, fx = s3.meshes(r, w['path'], _dirs()), s3.fixtures(r, w['defs'])
    return jsonify({'source': w['name'], 'stage': s3.stage(r), 'types': s3.STAGE_TYPES,
                    'meshes': ms, 'fixtures': fx,
                    'outside': s3.off_stage(r, ms=ms, fx=fx),
                    'groups': fg.groups(r),
                    'all_fixtures': [{'id': (f.findtext('ID') or '').strip(), 'name': (f.findtext('Name') or '').strip()}
                                     for f in (r.find('Engine').findall('Fixture') if r.find('Engine') is not None else [])],
                    'undo': len(w['undo']),
                    'dirty': qxw_io.qxw_bytes(r) != qxw_io.qxw_bytes(orig), **extra})


@bp.route('/state')
def state():
    w = _work()
    if w is None:
        return jsonify({'error': 'No workspace open.'}), 400
    return _state(w)


def _num(v):
    return None if v in (None, '') else float(v)


@bp.route('/op', methods=['POST'])
def op():
    w = _work()
    if w is None:
        return jsonify({'error': 'No workspace open.'}), 400
    d = request.get_json(force=True) or {}
    o = d.get('op')
    r, kw = w['root'], {'qxw_path': w['path'], 'mesh_dirs': _dirs()}
    if o == 'undo':
        if not w['undo']:
            return jsonify({'error': 'Nothing to undo.'}), 400
        w['root'] = w['undo'].pop()
        _sync(w, undo=True)
        return _state(w, message='Undone.')
    if o == 'reset':
        w['root'] = copy.deepcopy(w['start'])
        w['undo'] = []
        _sync(w, groups=True)
        return _state(w, message='All stage changes discarded.')
    snap = copy.deepcopy(r)
    try:
        mid = str(d.get('id', ''))
        if o == 'move':
            res = s3.move_to(r, mid, x=_num(d.get('x')), z=_num(d.get('z')), bottom=_num(d.get('bottom')), **kw)
            msg = f"Moved '{mid}'."
        elif o == 'floor':
            res = s3.on_floor(r, d.get('ids'), **kw)
            msg = f"{len(res['moved'])} mesh(es) put on the floor" + \
                  (f"; {len(res['skipped'])} skipped (model file not found)" if res['skipped'] else '') + '.'
        elif o == 'transform':
            res = s3.set_transform(r, mid, rot=d.get('rot'), scale=d.get('scale'), name=d.get('name'),
                                   res=d.get('res'), keep_floor=bool(d.get('keep_floor', True)), **kw)
            msg = 'Mesh updated.'
        elif o == 'add':
            res = s3.add_mesh(r, str(d.get('res', '')), name=str(d.get('name', '')),
                              x=_num(d.get('x')), z=_num(d.get('z')), **kw)
            msg = 'Mesh added on the floor.'
        elif o == 'arrange':
            res = s3.arrange(r, [str(i) for i in (d.get('ids') or [])], str(d.get('action', '')),
                             margin=_num(d.get('margin')) or 0, dx=_num(d.get('dx')) or 0,
                             dz=_num(d.get('dz')) or 0, dy=_num(d.get('dy')) or 0,
                             move=str(d.get('move') or 'all'), qxf_defs=w['defs'], **kw)
            msg = (f"{len(res['moved'])} item(s) placed" if res['moved'] else 'Already there')
            if res['skipped']:
                msg += f"; {len(res['skipped'])} skipped (model file not found)"
            if res['outside']:
                msg += f" — {len(res['outside'])} now reach(es) past the stage edge"
            msg += '.'
        elif o == 'move_fixture':
            res = s3.move_fixture(r, str(d.get('id', '')), x=_num(d.get('x')), z=_num(d.get('z')),
                                  bottom=_num(d.get('bottom')), qxf_defs=w['defs'])
            msg = 'Fixture moved.'
        elif o == 'duplicate':
            res = s3.duplicate_mesh(r, mid, **kw)
            msg = 'Mesh duplicated (0.5 m to the right).'
        elif o == 'remove':
            if d.get('ids'):
                res = s3.remove_meshes(r, d.get('ids'))
                msg = f"{len(res['removed'])} mesh(es) removed. Undo brings them back."
            else:
                res = s3.remove_mesh(r, mid)
                msg = 'Mesh removed.'
        elif o == 'inside':
            ids = d.get('ids')
            res = s3.bring_inside(r, None if not ids else [str(i) for i in ids], qxf_defs=w['defs'], **kw)
            msg = (f"{len(res['moved'])} item(s) moved back inside the stage" if res['moved']
                   else 'Everything already fits on the stage')
            if res['skipped']:
                msg += f"; {len(res['skipped'])} skipped (model file not found)"
            msg += '.'
        elif o in ('hide', 'show'):
            ids = [str(i) for i in (d.get('ids') or ([mid] if mid else []))]
            res = s3.set_hidden(r, ids, o == 'hide')
            msg = f"{len(ids)} mesh(es) {'hidden' if o == 'hide' else 'shown'}."
        elif o == 'aim':
            res = s3.aim_fixtures(r, [str(i) for i in (d.get('fixtures') or [])],
                                  point=d.get('point'), mesh=d.get('mesh'),
                                  where=str(d.get('where') or 'centre'), qxf_defs=w['defs'], **kw)
            msg = f"{len(res['aimed'])} fixture(s) aimed at {res['target']}."
        elif o == 'stage':
            t = d.get('type')
            res = s3.set_stage(r, type=None if t in (None, '') else int(t), w=_num(d.get('w')),
                               h=_num(d.get('h')), d=_num(d.get('d')),
                               keep_meshes=bool(d.get('keep_meshes', True)), refit=d.get('refit') or None,
                               qxf_defs=w['defs'], **kw)
            msg = {'keep': 'Stage updated — meshes and fixtures kept in place.',
                   'centre': 'Stage updated — meshes and fixtures kept around the centre.',
                   'scale': 'Stage updated — meshes and fixtures squeezed or stretched to the new size.',
                   'none': 'Stage updated.'}[res['refit']]
            if res['outside']:
                msg += f" {len(res['outside'])} item(s) do not fit on the stage."
        elif o == 'layout':
            lay = sl.get(str(d.get('layout') or ''))
            if lay is None:
                raise ValueError('That stage layout does not exist.')
            res = sl.apply(r, lay, mode=str(d.get('mode') or 'replace'),
                           set_stage=bool(d.get('set_stage', True)), **kw)
            msg = f"Layout '{lay['name']}': {res['added']} mesh(es) placed" + \
                  (f", {res['replaced']} replaced" if res['replaced'] else '') + \
                  (f"; {len(res['missing'])} model(s) not found here, blocks used" if res['missing'] else '') + \
                  (f"; {len(res['outside'])} reach(es) past the stage edge" if res['outside'] else '') + '.'
        elif o == 'group_new':
            res = fg.create(r, str(d.get('name', '')), [str(i) for i in (d.get('fixtures') or [])],
                            order=str(d.get('order') or 'stage'))
            msg = f"Group '{res['name']}' created with {len(res['fixtures'])} fixture(s)."
        elif o == 'group_update':
            res = fg.update(r, str(d.get('gid', '')), name=d.get('name'),
                            fixture_ids=None if d.get('fixtures') is None else [str(i) for i in d['fixtures']],
                            order=str(d.get('order') or 'stage'))
            msg = f"Group '{res['name']}' updated."
        elif o == 'group_delete':
            res = fg.delete(r, str(d.get('gid', '')))
            msg = f"Group '{res['name']}' deleted."
        else:
            return jsonify({'error': f'Unknown operation: {o}'}), 400
    except (s3.StageError, ValueError) as e:
        w['root'] = snap
        return jsonify({'error': str(e)}), 400
    w['undo'].append(snap)
    del w['undo'][:-UNDO_LIMIT]
    _sync(w, groups=o.startswith('group_'))
    return _state(w, message=msg, result=res)


# ── Stage layouts (v3.8.0) ───────────────────────────────────────────────────

@bp.route('/layouts')
def layouts():
    return jsonify({'layouts': sl.list_layouts(), 'roles': list(sl.ROLES)})


@bp.route('/layouts/<lid>')
def layout_one(lid):
    lay = sl.get(lid)
    if lay is None:
        return jsonify({'error': 'That stage layout does not exist.'}), 404
    out = {'layout': lay}
    try:
        wmm = float(request.args.get('w') or lay['stage']['w'] * 1000)
    except ValueError:
        wmm = lay['stage']['w'] * 1000
    out['walkways'] = sl.walkways_for(lay, wmm)
    return jsonify(out)


@bp.route('/layouts/save', methods=['POST'])
def layout_save():
    """Body: {name, description?, include_hidden?} → keeps the meshes of the stage
    being edited as one of your layouts."""
    w = _work()
    if w is None:
        return jsonify({'error': 'No workspace open.'}), 400
    d = request.get_json(force=True) or {}
    name = str(d.get('name') or '').strip()
    try:
        got = sl.from_root(w['root'], name, description=str(d.get('description') or ''),
                           qxw_path=w['path'], mesh_dirs=_dirs(), include_hidden=bool(d.get('include_hidden')))
        if not got['layout']['items']:
            return jsonify({'error': 'There are no meshes on this stage to keep as a layout.'}), 400
        if sl.reserved(got['layout']['name']):
            return jsonify({'error': f"'{got['layout']['name']}' is a built-in layout: choose another name."}), 400
        saved = sl.save(got['layout'])
    except sl.LayoutError as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({'ok': True, 'id': saved['id'], 'items': len(got['layout']['items']),
                    'skipped': got['skipped'], 'layouts': sl.list_layouts()})


@bp.route('/layouts/delete', methods=['POST'])
def layout_delete():
    lid = str((request.get_json(force=True) or {}).get('id') or '')
    if lid.startswith('builtin:') or not sl.delete(lid):
        return jsonify({'error': 'That layout is built in or does not exist.'}), 400
    return jsonify({'ok': True, 'layouts': sl.list_layouts()})


@bp.route('/library')
def library():
    return jsonify({'dirs': s3.library_dirs(), 'items': s3.library()[:2000]})


@bp.route('/thumb')
def thumb():
    p = os.path.abspath(request.args.get('path', ''))
    ok = p.lower().endswith('.obj') and os.path.isfile(p) and any(
        p.startswith(os.path.abspath(d) + os.sep) for d in s3.library_dirs())
    if not ok:
        return Response('', status=404)
    try:
        return Response(s3.thumb_svg(p), mimetype='image/svg+xml',
                        headers={'Cache-Control': 'max-age=3600'})
    except (OSError, ValueError):
        return Response('', status=404)


@bp.route('/library-dirs', methods=['POST'])
def library_dirs():
    try:
        dirs = s3.set_library_dirs((request.get_json(force=True) or {}).get('dirs') or [])
        return jsonify({'dirs': dirs, 'items': s3.library()[:2000]})
    except s3.StageError as e:
        return jsonify({'error': str(e)}), 400


@bp.route('/mesh-info', methods=['POST'])
def mesh_info():
    res = ((request.get_json(force=True) or {}).get('res') or '').strip()
    w = _work()
    info, path = s3.mesh_info(res, w['path'] if w else '', _dirs())
    if info is None:
        return jsonify({'error': 'Model file not found.'}), 404
    return jsonify({'size': [round(e * 1000) for e in info['ext']], 'vertices': info['count'],
                    'feet_at_zero': abs(info['min'][1]) < 1e-6})


@bp.route('/save', methods=['POST'])
def save():
    w = _work()
    if w is None:
        return jsonify({'error': 'No workspace open.'}), 400
    from core.doctor import check
    try:
        out_name = os.path.basename(qxw_io.next_version_name(w['name']))
        orig = w['start']
        defs = _defs(w['path'])
        old = {(f.code, f.location, f.message) for f in check(orig, defs).errors}
        new = [f for f in check(w['root'], defs).errors if (f.code, f.location, f.message) not in old]
        if new:
            return jsonify({'error': 'Doctor found new errors in the result; not exported.',
                            'findings': [f"{f.code} {f.location}: {f.message}" for f in new]}), 422
        out = copy.deepcopy(w['root'])
        ET.indent(out, space=' ')
        w['report'] = s3.report(orig, w['root'], w['name'], out_name, w['path'], _dirs())
        return Response(qxw_io.qxw_bytes(out), mimetype='application/octet-stream',
                        headers={'Content-Disposition': f'attachment; filename="{out_name}"',
                                 'X-Suggested-Filename': out_name,
                                 'Access-Control-Expose-Headers': 'X-Suggested-Filename'})
    except Exception as e:
        return jsonify({'error': _safe_err(e)}), 500


@bp.route('/save-report', methods=['POST'])
def save_report():
    qxw = ((request.get_json(force=True) or {}).get('qxw_path') or '').strip()
    if not _w.get('report'):
        return jsonify({'error': 'No report yet.'}), 400
    folder = os.path.dirname(os.path.abspath(qxw)) if qxw else ''
    if not qxw.lower().endswith('.qxw') or not os.path.isdir(folder):
        return jsonify({'error': 'Workspace folder not found.'}), 400
    rp = s3.report_path(os.path.abspath(qxw))
    with open(rp, 'w', encoding='utf-8') as fh:
        fh.write(_w['report'])
    return jsonify({'ok': True, 'path': rp, 'name': os.path.basename(rp)})
