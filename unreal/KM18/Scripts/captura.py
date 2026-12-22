"""Captura por SceneCapture2D (Lumen ativo, historico temporal persistente). VISTAS=[(nome,(x,y,z),(tx,ty,tz),fov)] em metros; RES=(w,h); ESPERA=segundos por vista."""
import unreal, math, os, time
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); PASTA = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Saved/Capturas")); os.makedirs(PASTA, exist_ok=True)
for a in AS.get_all_level_actors():
    if a.get_actor_label() == "_captura": AS.destroy_actor(a)
MUNDO = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); RT = unreal.RenderingLibrary.create_render_target2d(MUNDO, RES[0], RES[1], unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
CAP = AS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector()); CAP.set_actor_label("_captura"); K = CAP.capture_component2d
for k, v in dict(texture_target=RT, capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True).items(): K.set_editor_property(k, v)
fila = list(VISTAS); est = {"n": -1, "t": 0.}
def tick(dt):
    if est["n"] < 0:
        if not fila: unreal.unregister_slate_post_tick_callback(h); AS.destroy_actor(CAP); open(PASTA + "/pronto", "w").close(); return
        n, p, t, fov = fila.pop(0); dx, dy, dz = t[0] - p[0], -(t[1] - p[1]), t[2] - p[2]; K.set_editor_property("fov_angle", fov)
        CAP.set_actor_location_and_rotation(unreal.Vector(p[0]*100, -p[1]*100, p[2]*100), unreal.Rotator(0, math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))), False, True); est.update(n=0, t=time.time(), nome=n)
    K.capture_scene(); est["n"] += 1
    if time.time() - est["t"] > ESPERA and est["n"] > 40: unreal.RenderingLibrary.export_render_target(MUNDO, RT, PASTA, est["nome"] + ".png"); est["n"] = -1
if os.path.exists(PASTA + "/pronto"): os.remove(PASTA + "/pronto")
h = unreal.register_slate_post_tick_callback(tick); print("fila", len(fila))
