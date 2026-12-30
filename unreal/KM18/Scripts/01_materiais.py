"""Importa texturas e cria materiais-mestre, instancias e parametros de ambiente."""
import unreal, os, glob
RAIZ = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "../../art/unreal"))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EL = unreal.EditorAssetLibrary; ME = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty; TX, MT = "/Game/KM18/Texturas", "/Game/KM18/Materiais"
fs = list({os.path.basename(f)[:-4]: f for e in ("png", "jpg") for f in glob.glob(RAIZ + "/texturas/*." + e)}.values()); tasks = []      # a versao escaneada (jpg) vence a gerada (png)
for f in fs:
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = TX; t.automated = True; t.replace_existing = True; t.save = False; tasks.append(t)
AT.import_asset_tasks(tasks)
for f in fs:
    n = os.path.basename(f)[:-4]; a = EL.load_asset(f"{TX}/{n}")
    if n.endswith("_N"): a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb", False)
    elif not n.endswith("_C"): a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); a.set_editor_property("srgb", False)
    EL.save_loaded_asset(a, False)
def novo(nome, cls, fab, pasta=MT):
    p = f"{pasta}/{nome}"; return EL.load_asset(p) if EL.does_asset_exist(p) else AT.create_asset(nome, pasta, cls, fab)
mpc = novo("MPC_Ambiente", unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
def sp(n, v): p = unreal.CollectionScalarParameter(); p.set_editor_property("parameter_name", n); p.set_editor_property("default_value", v); return p
if not mpc.get_editor_property("scalar_parameters"): mpc.set_editor_property("scalar_parameters", [sp("Noite", 0.), sp("Molhado", 0.)]); EL.save_loaded_asset(mpc, False)
class G:
    def __init__(s, nome): s.m = novo(nome, unreal.Material, unreal.MaterialFactoryNew()); ME.delete_all_material_expressions(s.m); s.y = 0; s.m.set_editor_property("used_with_nanite", True); s.m.set_editor_property("used_with_instanced_static_meshes", True)
    def e(s, cls, **k):
        x = ME.create_material_expression(s.m, getattr(unreal, "MaterialExpression" + cls), -900, s.y); s.y += 90
        for a, v in k.items(): x.set_editor_property(a, v)
        return x
    def l(s, a, b, pin="", out=""): 
        if not ME.connect_material_expressions(a, out, b, pin): raise RuntimeError(f"{s.m.get_name()}: {a.get_name()}.{out} -> {b.get_name()}.{pin}")
        return b
    def o(s, a, prop, out=""): 
        if not ME.connect_material_property(a, out, prop): raise RuntimeError(f"{s.m.get_name()} saida {prop}")
    def sc(s, n, v): return s.e("ScalarParameter", parameter_name=n, default_value=v)
    def hl(s, code, ins, tipo=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
        L = []
        for n in ins: i = unreal.CustomInput(); i.set_editor_property("input_name", n); L.append(i)
        c = s.e("Custom", code=code, output_type=tipo, inputs=L, description="KM18")
        for n, (a, out) in ins.items(): s.l(a, c, n, out)
        return c
    def fim(s): ME.recompile_material(s.m); EL.save_loaded_asset(s.m, False)
def tinta(g):
    v = g.e("VertexColor"); d = [g.e("PerInstanceCustomData", data_index=i, const_default_value=1.) for i in range(3)]; c = g.hl("return V*float3(R,G_,B_);", {"V": (v, ""), "R": (d[0], ""), "G_": (d[1], ""), "B_": (d[2], "")}); return v, c
F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
def superficie(nome, desgaste=False):
    g = G(nome); esc = g.sc("Escala", 2.); uv = g.e("TextureCoordinate"); w = g.e("WorldPosition"); u = g.hl("return UV/E;", {"UV": (uv, ""), "E": (esc, "")}, unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    tx = {}
    for k, st in (("C", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR), ("N", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), ("R", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)): t = g.e("TextureSampleParameter2D", parameter_name="Tex" + k, texture=EL.load_asset(f"{TX}/T_Concreto_{k}"), sampler_type=st); g.l(u, t, "UVs"); tx[k] = t
    mu = g.hl("return float2(W.x+W.z*.37, W.y+W.z*.71)/1900;", {"W": (w, "")}, unreal.CustomMaterialOutputType.CMOT_FLOAT2); ma = g.e("TextureSample", texture=EL.load_asset(f"{TX}/T_Macro_M"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); g.l(mu, ma, "UVs")
    v, t = tinta(g); var = g.sc("Variacao", .08); suj = g.sc("Sujeira", 1.); bri = g.sc("Brilho", 1.); ver = g.sc("Verde", 0.); mol = g.e("CollectionParameter", collection=mpc, parameter_name="Molhado"); ng = g.e("VertexNormalWS")
    c = g.hl("float d=saturate((1-A)*S*(.75+.35*M.b+.2*M.g)); float3 c=C*T*Br*(1-Va+2*Va*M.r); c=lerp(c, dot(c,float3(.3,.6,.1))*float3(.62,.86,.28), Ve*smoothstep(.40,.62,M.g)); c=lerp(c, c*float3(.60,.56,.51), d); return c*lerp(1,.55,Mo*saturate(N.z+.25));", {"C": (tx["C"], "RGB"), "T": (t, ""), "M": (ma, "RGB"), "A": (v, "A"), "S": (suj, ""), "Br": (bri, ""), "Ve": (ver, ""), "Va": (var, ""), "Mo": (mol, ""), "N": (ng, "")}); 
    if desgaste:                                                       # tinta caida perto do chao e nas manchas grandes: mostra o reboco de baixo
        uw = g.hl("return UV/1.7;", {"UV": (uv, "")}, unreal.CustomMaterialOutputType.CMOT_FLOAT2); de = g.e("TextureSample", texture=EL.load_asset(f"{TX}/T_Desgaste_M"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); g.l(uw, de, "UVs"); fd = g.sc("Desgaste", 1.)
        k = g.hl("return saturate(D.r*F*(smoothstep(.12,.55,1-A)*smoothstep(.34,.62,M.g)+.55*smoothstep(.66,.84,M.r)*smoothstep(.45,.7,M.b)));", {"D": (de, "RGB"), "F": (fd, ""), "A": (v, "A"), "M": (ma, "RGB")}, F1)
        c = g.hl("return lerp(C, float3(.30,.285,.26)*(.45+1.1*D.g)*lerp(1,.55,Mo), K);", {"C": (c, ""), "D": (de, "RGB"), "K": (k, ""), "Mo": (mol, "")})
    g.o(c, MP.MP_BASE_COLOR)
    r = g.hl("float r=lerp(O.g, .93, saturate((1-A)*S*.6)); float poca=smoothstep(.42,.62,M.r)*smoothstep(.95,.99,N.z); return lerp(r, lerp(r*.55,.06,poca), Mo*saturate(N.z+.2));", {"O": (tx["R"], "RGB"), "A": (v, "A"), "S": (suj, ""), "M": (ma, "RGB"), "Mo": (mol, ""), "N": (ng, "")}, F1); g.o(r, MP.MP_ROUGHNESS); g.o(tx["R"], MP.MP_METALLIC, "B"); g.o(tx["R"], MP.MP_AMBIENT_OCCLUSION, "R")
    fn = g.sc("ForcaNormal", 1.); n = g.hl("float k=F*(1-Mo*.5*smoothstep(.95,.99,N.z)); return normalize(float3(X.xy*k, X.z));", {"X": (tx["N"], "RGB"), "F": (fn, ""), "Mo": (mol, ""), "N": (ng, "")}); g.o(n, MP.MP_NORMAL); g.fim(); return g.m
def liso(nome, coat=False):
    g = G(nome); v, t = tinta(g); cor = g.e("VectorParameter", parameter_name="Cor", default_value=unreal.LinearColor(1, 1, 1, 1)); c = g.hl("return T*C;", {"T": (t, ""), "C": (cor, "")}); g.o(c, MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .5), MP.MP_ROUGHNESS); g.o(g.sc("Metal", 0.), MP.MP_METALLIC)
    if coat: g.m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT); g.o(g.sc("Verniz", 1.), MP.MP_CUSTOM_DATA0); g.o(g.sc("RugVerniz", .06), MP.MP_CUSTOM_DATA1)
    g.fim(); return g.m
def luz(nome):
    """Emissivo com ciclo opcional de semaforo (Inicio/Fim em fracao de 60 s; fase no dado de instancia 3)."""
    g = G(nome); v, t = tinta(g); no = g.e("CollectionParameter", collection=mpc, parameter_name="Noite"); ti = g.e("Time"); f = g.e("PerInstanceCustomData", data_index=3, const_default_value=0.)
    cor = g.e("VectorParameter", parameter_name="Cor", default_value=unreal.LinearColor(1, 1, 1, 1)); k = {n: (g.sc(n, x), "") for n, x in (("Dia", .5), ("NoiteF", 8.), ("Inicio", 0.), ("Fim", 1.))}
    e = g.hl("float p=frac(Ti/60+Fa); float on=step(Inicio,p)*step(p,Fim); return T*C*lerp(Dia,NoiteF,No)*lerp(.02,1,on);", {"T": (t, ""), "C": (cor, ""), "No": (no, ""), "Ti": (ti, ""), "Fa": (f, ""), **k}); g.o(e, MP.MP_EMISSIVE_COLOR); g.o(g.hl("return T*C*.6;", {"T": (t, ""), "C": (cor, "")}), MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .35), MP.MP_ROUGHNESS); g.fim(); return g.m
def vidro():
    """Vidro opaco com sala em paralaxe: evita translucidez cara e funciona com Nanite."""
    g = G("M_Vidro"); uv = g.e("TextureCoordinate"); cv = g.e("CameraVectorWS"); tr = g.e("Transform", transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT); g.l(cv, tr); w = g.e("WorldPosition"); no = g.e("CollectionParameter", collection=mpc, parameter_name="Noite"); ri = g.e("PerInstanceRandom"); fr = g.e("Fresnel", exponent=5., base_reflect_fraction=.04)
    code = """float id=frac(sin(dot(floor(float3(W.xy/310,W.z/285)),float3(12.98,78.23,37.7))+Ri*91.7)*43758.5);
float id2=frac(id*37.13); float id3=frac(id*113.7); float3 d=-normalize(V); d.z=min(d.z,-.02); float3 S=float3(3.0,2.7,2.2+id*2.5); float3 p=float3(frac(UV.x/S.x+id2)*S.x, frac(1-UV.y+.0001>0? (1-UV.y)/S.y : 0)*S.y, 0); d.y=-d.y;
float3 t; t.x=(d.x>0?(S.x-p.x):-p.x)/(abs(d.x)<1e-4?1e-4:d.x); t.y=(d.y>0?(S.y-p.y):-p.y)/(abs(d.y)<1e-4?1e-4:d.y); t.z=S.z/-d.z; float m=min(t.x,min(t.y,t.z)); float3 h=p+d*m; float dep=saturate(-h.z/S.z);
float3 wall=lerp(float3(.55,.50,.43),float3(.42,.50,.53),id3); float3 c=wall; if(m==t.y) c=d.y>0?float3(.62,.61,.58):float3(.25,.17,.11); if(m==t.z){ c=wall*.85; float mv=step(h.y,1.1+id2*.9)*step(frac(h.x*.7+id),.62); c=lerp(c,lerp(float3(.20,.12,.07),float3(.30,.32,.34),id2),mv);} 
float dia=lerp(.42,.05,sqrt(dep)); float cort=step(id3,.45)*step(abs(frac(UV.x*.66+id)-.5),.30); float fold=.8+.2*sin(UV.x*70); float3 cc=lerp(float3(.70,.67,.60),float3(.50,.55,.58),id2)*fold;
float on=step(.52,frac(id*7.77)); float3 luz=lerp(float3(1,.62,.28),float3(.85,.92,1),step(.7,id2)); float3 r=lerp(c*dia, cc*.34, cort); float3 n=lerp(c*(1.2-dep*.7), cc*.8, cort)*luz*on*1.5; return lerp(r*DiaF, n, No);"""
    i = g.hl(code, {"UV": (uv, ""), "V": (tr, ""), "W": (w, ""), "No": (no, ""), "Ri": (ri, ""), "DiaF": (g.sc("BrilhoInterno", 1.6), "")}); esc = g.sc("Escurecer", 1.); em = g.hl("return I*E*(1-F)*.55;", {"I": (i, ""), "E": (esc, ""), "F": (fr, "")}); g.o(em, MP.MP_EMISSIVE_COLOR); b = g.hl("return I*0+float3(.012,.016,.017);", {"I": (i, "")}); g.o(b, MP.MP_BASE_COLOR)
    g.o(g.sc("Rugosidade", .045), MP.MP_ROUGHNESS); g.o(g.sc("Especular", .75), MP.MP_SPECULAR); g.fim(); return g.m
def vidro_loja():
    """Vidro translucido fino, so nas lojas em que se entra (malhas _Transp, fora do Nanite)."""
    g = G("M_VidroLoja"); g.m.set_editor_property("used_with_nanite", False); g.m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); g.m.set_editor_property("two_sided", True); g.m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    g.o(g.e("Constant3Vector", constant=unreal.LinearColor(.02, .03, .03, 1)), MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .03), MP.MP_ROUGHNESS); g.o(g.sc("Especular", .5), MP.MP_SPECULAR); f = g.e("Fresnel", exponent=5., base_reflect_fraction=.04); g.o(g.hl("return saturate(.10+.75*F);", {"F": (f, "")}, F1), MP.MP_OPACITY); g.fim(); return g.m
def roupa():
    """Tecido com listras ou xadrez opcionais; Modo 0 liso, 1 listras, 2 xadrez."""
    g = G("M_Roupa"); g.m.set_editor_property("used_with_skeletal_mesh", True); uv = g.e("TextureCoordinate"); a = g.e("VectorParameter", parameter_name="Cor", default_value=unreal.LinearColor(1, 1, 1, 1)); b = g.e("VectorParameter", parameter_name="Cor2", default_value=unreal.LinearColor(1, 1, 1, 1))
    g.o(g.hl("float2 p=UV*Fr; float l=smoothstep(.46,.54,abs(frac(p.y)-.5)*2); float k=smoothstep(.62,.70,abs(frac(p.x)-.5)*2); float w=Mo<.5?0:(Mo<1.5?l:.5*(l+k)); float t=.94+.06*sin(UV.x*900)*sin(UV.y*900); return lerp(A,B,w)*t;", {"UV": (uv, ""), "A": (a, ""), "B": (b, ""), "Fr": (g.sc("Frequencia", 6.), ""), "Mo": (g.sc("Modo", 0.), "")}), MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .88), MP.MP_ROUGHNESS); g.fim(); return g.m
MB, MP_, ML, MC, MU, MV = superficie("M_Superficie"), superficie("M_Parede", True), liso("M_Liso"), liso("M_PinturaAuto", True), luz("M_Luz"), vidro()
def inst(n, pai, **k):
    a = novo("MI_" + n, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(a, pai)
    for p, v in k.items():
        if p == "tex":
            for s in "CNR": ME.set_material_instance_texture_parameter_value(a, "Tex" + s, EL.load_asset(f"{TX}/T_{v}_{s}"))
        elif isinstance(v, tuple): ME.set_material_instance_vector_parameter_value(a, p, unreal.LinearColor(*v, 1))
        else: ME.set_material_instance_scalar_parameter_value(a, p, v)
    ME.update_material_instance(a); EL.save_loaded_asset(a, False)
for n, e, k in (("Reboco", 2.6, {}), ("Concreto", 2.7, dict(Brilho=.92)), ("Tijolo", 1.2, {}), ("Tijolinho", 1., {}), ("Telha", 2.5, {}), ("Fibro", 1.8, {}), ("Asfalto", 4.5, dict(Variacao=.12, Brilho=.62)), ("Calcada", 2, dict(Variacao=.10, Brilho=.86)), ("Ladrilho", 1.2, {}), ("Pastilha", .8, {}), ("Azulejo", 1.2, {}), ("Madeira", 1.2, {}), ("MetalPintado", 2, dict(Variacao=.06)), ("Galvanizado", 1, dict(Variacao=.08)), ("Terra", 3, {}), ("Grama", 2, dict(Variacao=.2, Brilho=.9)), ("Casca", 1, {}), ("Porcelanato", 1.2, dict(Variacao=.02)), ("Forro", 1.2, dict(Variacao=.02))): inst(n, MB, tex=n, Escala=float(e), **k)
inst("Pintura", MP_, tex="Pintura", Escala=3., Desgaste=1.); inst("Guia", MB, tex="Concreto", Escala=2., Variacao=.08, Brilho=.88); inst("Quintal", MB, tex="Terra", Escala=3., Variacao=.2, Brilho=.85, Verde=.8); inst("Granito", MB, tex="Azulejo", Escala=6., Variacao=.1); inst("Faixa", MB, tex="Pintura", Escala=1.3, Variacao=.12)
for n, r, m, c in (("Aluminio", .34, .35, (.8, .8, .8)), ("Plastico", .48, 0., (1, 1, 1)), ("Borracha", .82, 0., (1, 1, 1)), ("Lona", .78, 0., (1, 1, 1)), ("Placa", .42, 0., (1, 1, 1)), ("Letreiro", .38, 0., (1, 1, 1)), ("Escuro", .9, 0., (.012, .012, .012)), ("VidroClaro", .06, 0., (.12, .17, .17)), ("Vidrado", .08, 0., (1, 1, 1)), ("Espelho", .16, .55, (.50, .56, .58)), ("VidroAuto", .035, 0., (.006, .008, .009))): inst(n, ML, Rugosidade=r, Metal=m, Cor=c)
inst("PinturaInterna", ML, Rugosidade=.72, Metal=0.); inst("Esmalte", ML, Rugosidade=.38, Metal=0.); inst("PisoMadeira", MB, tex="Madeira", Escala=1.6, Variacao=.03, Sujeira=0., ForcaNormal=.4, Brilho=.9); inst("Granito", ML, Rugosidade=.22, Metal=0., Cor=(.055, .054, .052)); inst("PinturaAuto", MC, Rugosidade=.32, Metal=.25, Cor=(1, 1, 1)); inst("Vidro", MV); inst("VidroLoja", vidro_loja()); roupa()
for n, c, d, k in (("LuzPublica", (1, .83, .62), .05, dict(NoiteF=30.)), ("LuzPainel", (.55, .72, .85), .8, dict(NoiteF=5.)), ("LuzLetreiro", (1, 1, 1), .35, dict(NoiteF=2.6)), ("LuzFria", (.92, .97, 1), 260., dict(NoiteF=14.)), ("LuzQuente", (1, .72, .42), 200., dict(NoiteF=14.)), ("Farol", (.8, .85, .9), .05, dict(NoiteF=.3)), ("Lanterna", (.5, .01, .008), .06, dict(NoiteF=.5)), ("LuzFreio", (1, .03, .015), 3.5, dict(NoiteF=9.)), ("LuzVerde", (.02, 1, .32), 9., dict(NoiteF=9., Inicio=0., Fim=.42)), ("LuzAmarela", (1, .48, .01), 9., dict(NoiteF=9., Inicio=.42, Fim=.47)), ("LuzVermelha", (1, .015, .01), 9., dict(NoiteF=9., Inicio=.47, Fim=1.))): inst(n, MU, Cor=c, Dia=d, **k)
print("materiais", len(EL.list_assets(MT)), "texturas", len(EL.list_assets(TX)))
for m in (MB, MP_, ML, MC, MU, MV): s = ME.get_statistics(m); print(m.get_name(), s.num_pixel_shader_instructions, s.num_samplers)
