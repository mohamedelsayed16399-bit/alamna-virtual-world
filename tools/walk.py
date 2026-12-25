import sys, json
from playwright.sync_api import sync_playwright
url = sys.argv[1]
PROFILE = json.dumps({"id":"TEST1234","name":"بطل","body":2,"head":1,"hat":1,"pet":1,"fed":3,
  "coins":500,"floor":0,"wall":0,"items":[],"friends":[],"best":0,"ob":1,"owned":[],"daily":{"d":"","streak":0}})
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg = b.new_page(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True)
    pg.route("**unpkg.com/**", lambda r: r.abort())
    pg.add_init_script(f"const _p={PROFILE};const _d=new Date();_p.daily={{d:_d.getFullYear()+'-'+(_d.getMonth()+1)+'-'+_d.getDate(),streak:1}};localStorage.setItem('ealam_me',JSON.stringify(_p));localStorage.setItem('ealam_seen','1')")
    pg.goto(url, wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(4000)
    pg.evaluate("""() => { applySky=()=>{}; hemi.intensity=0.95; sun.intensity=0.85; sun.position.set(18,26,12);
      const st=document.createElement('style'); st.textContent='#toast,#log{display:none!important}'; document.head.appendChild(st);
      starObjs.forEach(s=>{if(s.m)s.m.visible=false});
      player.root.position.set(6,0,6); yaw=2.2; pitch=0.4; dist=8.5; camT.set(6,1,6); keys['w']=true;
      for (let i=0;i<10;i++) frame(performance.now()+i*50); }""")
    pg.screenshot(path="screenshots/after-walk.png", timeout=90000)
    print(pg.evaluate("() => ({x:+player.root.position.x.toFixed(2), z:+player.root.position.z.toFixed(2), legL:+player.av.userData.legs[0].rotation.x.toFixed(2), legR:+player.av.userData.legs[1].rotation.x.toFixed(2)})"))
    b.close()
