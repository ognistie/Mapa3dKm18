"""Varre as rotas de calcada com a capsula do pedestre, e as de carro com o sensor de BP_VeiculoSimulado, e lista o que bloqueia. Uso: python Scripts/send.py Scripts/varre_calcada.py 100"""
import unreal, collections
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); SL = unreal.SystemLibrary; V = unreal.Vector; Q = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_class().get_name() != "BP_Rota_C": continue
    carro = a.get_actor_label().startswith("Rota_")
    sp = a.get_component_by_class(unreal.SplineComponent); n = int(sp.get_spline_length() // 50); P = []; C = collections.OrderedDict()
    for i in range(n + 1):
        p = sp.get_location_at_distance_along_spline(i * 50., unreal.SplineCoordinateSpace.WORLD); h = SL.line_trace_single(W, p + V(0, 0, 60), p - V(0, 0, 150), Q, True, [], NO, True); P.append((i * .5, V(p.x, p.y, h.to_tuple()[4].z if h else p.z), h.to_tuple()[9].get_actor_label() if h and h.to_tuple()[9] else None))
    degrau = [(d, round(q.z - p.z)) for (_, p, _), (d, q, _) in zip(P, P[1:]) if abs(q.z - p.z) > 45]
    for (d, p, _), (_, q, _) in zip(P, P[1:]):
        h = SL.sphere_trace_single(W, p + V(0, 0, 80), q + V(0, 0, 80), 70., unreal.TraceTypeQuery.TRACE_TYPE_QUERY2, False, [], NO, True) if carro else SL.capsule_trace_single(W, p + V(0, 0, 115), q + V(0, 0, 115), 35., 65., Q, False, [], NO, True)
        if h: t = h.to_tuple(); C.setdefault((t[9].get_actor_label() if t[9] else "?", t[10].get_name() if t[10] else "?"), []).append((d, round(t[5].x / 100, 1), round(t[5].y / 100, 1)))
    print(a.get_actor_label(), "pontos", n, "sem chao", sum(q is None for *_, q in P), "degraus", degrau[:8])
    for k, v in C.items(): print("  ", k, len(v), v[:4])
