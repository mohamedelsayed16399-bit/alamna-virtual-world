import sys, json
from playwright.sync_api import sync_playwright
# usage: shoot.py <url> <prefix>
url, prefix = sys.argv[1], sys.argv[2]
errs = []
PROFILE = json.dumps({"id":"TEST1234","name":"بطل","body":2,"head":1,"hat":1,"pet":1,"fed":3,
  "coins":500,"floor":0,"wall":0,"items":[["rug",5,6,0],["sofa",3,3,0],["plant",1,1,0],["tv",10,2,0]],
  "friends":[],"best":0,"ob":1,"owned":[],"daily":{"d":"","streak":0}})
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg = b.new_page(viewport={"width":390,"height":844}, device_scale_factor=1, is_mobile=True, has_touch=True,
        user_agent="Mozilla/5.0 (Linux; Android 14; SM-A165F) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36")
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.route("**unpkg.com/**", lambda r: r.abort())  # mqtt optional; game guards typeof mqtt
    pg.add_init_script(f"const _p={PROFILE};const _d=new Date();_p.daily={{d:_d.getFullYear()+'-'+(_d.getMonth()+1)+'-'+_d.getDate(),streak:1}};localStorage.setItem('ealam_me',JSON.stringify(_p));localStorage.setItem('ealam_seen','1')")
    pg.goto(url, wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(3500)
    pg.evaluate("() => { applySky = () => {}; scene.background = new THREE.Color(0x8fd3ff); scene.fog = new THREE.Fog(0x8fd3ff, 55, 120); hemi.intensity = 0.95; sun.intensity = 0.85; sun.position.set(18,26,12); sun.color.set(0xfff2d8); hemi.color.set(0xcfe8ff); hemi.groundColor.set(0x5a7a4a); skyDome.visible=true; skyDome.material.uniforms.top.value.set(0x2f7fc4); skyDome.material.uniforms.mid.value.set(0x8fd3ff); skyDome.material.uniforms.bot.value.set(0xeaf7ff); isNight = false; nightStars.visible = false; moon.visible = false; }")
    state = pg.evaluate("() => ({room: room.type, px: player.root.position.x, pz: player.root.position.z, bots: bots.length, three: THREE.REVISION})")
    print("STATE", json.dumps(state, ensure_ascii=False))
    pg.screenshot(path=f"{prefix}-plaza.png", timeout=90000)
    # closeup: player front, camera low/near, bots lined beside
    pg.evaluate("""() => { player.root.position.set(6,0,-6); player.yaw=0; player.root.rotation.y=0;
      bots.forEach((b,i)=>{ b.root.position.set(2.8+i*2.1,0,-4.5); b.yaw=0; b.root.rotation.y=0; b.tgt=null; b.wait=999; });
      yaw=0; pitch=0.3; dist=7.2; camT.set(6,1,-6); starObjs.forEach(s=>{if(s.m)s.m.visible=false}); }""")
    pg.evaluate("() => { const st=document.createElement('style');st.textContent='#toast,#log{display:none!important}';document.head.appendChild(st); starObjs.forEach(s=>{if(s.m)s.m.visible=false}); }")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{prefix}-closeup.png", timeout=90000)
    # walk cycle mid-stride
    pg.evaluate("() => { player.root.position.set(6,0,6); yaw=2.2; pitch=0.42; dist=9; camT.set(6,1,6); keys['w']=true; starObjs.forEach(s=>{if(s.m)s.m.visible=false}); }")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{prefix}-walk.png", timeout=90000)
    pg.evaluate("() => { keys['w']=false; }")
    # home interior
    pg.evaluate("() => { goMyHome(); scene.background=new THREE.Color(0x1b2340); scene.fog=null; skyDome.visible=false; }")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{prefix}-home.png", timeout=90000)
    b.close()
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
