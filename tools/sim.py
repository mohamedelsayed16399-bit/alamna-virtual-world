import sys, json
from playwright.sync_api import sync_playwright
url = sys.argv[1]
errs, out = [], {}
PROFILE = json.dumps({"id":"TEST1234","name":"بطل","body":2,"head":1,"hat":1,"pet":1,"fed":3,
  "coins":500,"floor":0,"wall":0,"items":[["rug",5,6,0],["sofa",3,3,0],["plant",1,1,0]],
  "friends":[],"best":0,"ob":1,"owned":[],"daily":{"d":"","streak":0}})
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg = b.new_page(viewport={"width":390,"height":844}, device_scale_factor=1, is_mobile=True, has_touch=True,
        user_agent="Mozilla/5.0 (Linux; Android 14; SM-A165F) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36")
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.route("**unpkg.com/**", lambda r: r.abort())
    pg.add_init_script(f"const _p={PROFILE};const _d=new Date();_p.daily={{d:_d.getFullYear()+'-'+(_d.getMonth()+1)+'-'+_d.getDate(),streak:1}};localStorage.setItem('ealam_me',JSON.stringify(_p));localStorage.setItem('ealam_seen','1')")
    pg.goto(url, wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(4000)
    out['boot'] = pg.evaluate("""() => ({room: room.type, bots: bots.length, three: THREE.REVISION,
      loading: document.getElementById('loading').style.display,
      joints: {arms: player.av.userData.arms.length, elbows: player.av.userData.elbows.length,
               legs: player.av.userData.legs.length, knees: player.av.userData.knees.length,
               torso: !!player.av.userData.torso, head: !!player.av.userData.headG},
      calls: renderer.info.render.calls, tris: renderer.info.render.triangles})""")
    out['walk'] = pg.evaluate("""() => { player.root.position.set(0,0,14); yaw=0; keys['w']=true;
      let lo=9,hi=-9,loR=9,hiR=-9,knee=0; const z0=player.root.position.z;
      for (let i=0;i<14;i++){ frame(performance.now()+i*50);
        const l=player.av.userData.legs[0].rotation.x, r=player.av.userData.legs[1].rotation.x;
        lo=Math.min(lo,l); hi=Math.max(hi,l); loR=Math.min(loR,r); hiR=Math.max(hiR,r);
        knee=Math.max(knee,player.av.userData.knees[0].rotation.x); }
      keys['w']=false;
      return {z_from:z0, z_to:+player.root.position.z.toFixed(2),
        legL:[+lo.toFixed(2),+hi.toFixed(2)], legR:[+loR.toFixed(2),+hiR.toFixed(2)], knee_max:+knee.toFixed(2)}; }""")
    # dance + emote + say
    out['dance'] = pg.evaluate("""() => { player.emote('💃'); player.say('أهلاً'); return {dance: player.dance>0, bubble: !!player.bubble}; }""")
    pg.wait_for_timeout(600)
    # room tour
    rooms = []
    for r in ['arcade','cafe','park','garden','beach','race']:
        try:
            pg.evaluate(f"() => enterRoom('{r}',{{}})")
            pg.wait_for_timeout(900)
            rooms.append(pg.evaluate("() => room.type"))
        except Exception as e:
            rooms.append(f"{r}:ERR {e}")
    pg.evaluate("() => goMyHome()"); pg.wait_for_timeout(900)
    rooms.append(pg.evaluate("() => room.type"))
    pg.evaluate("() => goPlaza('home')"); pg.wait_for_timeout(900)
    rooms.append(pg.evaluate("() => room.type"))
    out['rooms'] = rooms
    # avatar variants incl hats/pets extremes (build only)
    out['variants'] = pg.evaluate("""() => { let ok=0; for (const a of [{b:0,h:0,a:0},{b:35,h:13,a:50,p:30,q:30,l:6},{b:17,h:7,a:33,p:8},{b:5,h:3,a:18,p:24}]) {
      const g = buildAvatar(a); let meshes=0; g.traverse(o=>{if(o.isMesh)meshes++}); if (meshes>5 && g.userData.legs.length===2) ok++; }
      return ok + '/4'; }""")
    # save persistence
    out['save'] = pg.evaluate("""() => { me.coins = 777; saveMe(); const back = JSON.parse(localStorage.getItem('ealam_me'));
      return {coins: back.coins, items: back.items.length, id: back.id}; }""")
    # fps over 3s in plaza
    t0 = pg.evaluate("() => tClock"); pg.wait_for_timeout(3000)
    out['fps_swiftshader_load8'] = round((pg.evaluate('() => tClock') - t0) / 3 * 60)
    out['calls_plaza'] = pg.evaluate("() => ({calls: renderer.info.render.calls, tris: renderer.info.render.triangles})")
    b.close()
errs = [e for e in errs if 'ERR_FAILED' not in e]  # aborted mqtt CDN (optional, guarded)
print(json.dumps(out, ensure_ascii=False, indent=1))
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
