# triangle budget: soft parts keep their silhouette and folds with far fewer triangles
if not FAST:
    for q in PARTS:
        n = q['o'].name.split('.')[0]; r = dict(shirt=.30, trousers=.36, headwrap=.55, cowl=.42, boot=.5, mail=.6, shinwrap=.8, sash=.6, hood=.5, cloak=.5, veil=.5).get(n); r = globals().get('THIN', {}).get(n, r)
        if r: mod(q['o'], 'DECIMATE', ratio=r)
