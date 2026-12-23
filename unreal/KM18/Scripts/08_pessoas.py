"""Importa corpos, rostos, roupas, cabelos e acessorios no esqueleto do Mannequin, com materiais proprios. Em Saved/Pessoa/importa.txt fica o que importar: "materiais", corpos (H1 H2 M1 M2) ou "ligar"."""
import unreal, os, glob
_P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); exec(open(_P + "Scripts/bp.py", encoding="utf-8").read()); exec(open(_P + "Scripts/pessoas_guarda.py", encoding="utf-8").read())
RAIZ = os.path.abspath(os.path.join(_P, "../../art/unreal")); DST = "/Game/KM18/Pessoas"; TX = DST + "/Tex"; SK = EL.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"); ME = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; F1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
OQUE = open(_P + "Saved/Pessoa/importa.txt").read().split() if os.path.exists(_P + "Saved/Pessoa/importa.txt") else ["materiais", *CORPOS, "ligar"]
def cria(n, cls_, fab): p = f"{DST}/{n}"; return EL.load_asset(p) if EL.does_asset_exist(p) else AT.create_asset(n, DST, cls_, fab)
class G:
    def __init__(s, nome): s.m = cria(nome, unreal.Material, unreal.MaterialFactoryNew()); ME.delete_all_material_expressions(s.m); s.y = 0; s.m.set_editor_property("used_with_skeletal_mesh", True); s.m.set_editor_property("used_with_morph_targets", True)
    def e(s, c, **k):
        x = ME.create_material_expression(s.m, getattr(unreal, "MaterialExpression" + c), -900, s.y); s.y += 90; [x.set_editor_property(a, v) for a, v in k.items()]; return x
    def l(s, a, b, pin="", out=""): assert ME.connect_material_expressions(a, out, b, pin), (s.m.get_name(), pin); return b
    def o(s, a, p, out=""): assert ME.connect_material_property(a, out, p), (s.m.get_name(), p)
    def sc(s, n, v): return s.e("ScalarParameter", parameter_name=n, default_value=float(v))
    def vc(s, n, c): return s.e("VectorParameter", parameter_name=n, default_value=unreal.LinearColor(*c, 1))
    def hl(s, code, ins, tipo=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
        L = []
        for n in ins: i = unreal.CustomInput(); i.set_editor_property("input_name", n); L.append(i)
        c = s.e("Custom", code=code, output_type=tipo, inputs=L, description="KM18"); [s.l(a, c, n, out) for n, (a, out) in ins.items()]; return c
    def t(s, n, tipo="COLOR", par=None, uv=None):
        k = dict(texture=EL.load_asset(f"{TX}/{n}"), sampler_type=getattr(unreal.MaterialSamplerType, "SAMPLERTYPE_" + tipo)); x = s.e("TextureSampleParameter2D", parameter_name=par, **k) if par else s.e("TextureSample", **k); uv and s.l(uv, x, "UVs"); return x
    def fim(s): ME.recompile_material(s.m); EL.save_loaded_asset(s.m, False); return s.m
def materiais():
    T = []
    for f in glob.glob(RAIZ + "/pessoas/tex/*.png"): t = unreal.AssetImportTask(); t.filename = f; t.destination_path = TX; t.automated = True; t.replace_existing = True; t.save = False; T.append(t)
    AT.import_asset_tasks(T)
    for t in T:
        n = os.path.basename(t.filename)[:-4]; a = EL.load_asset(f"{TX}/{n}")
        if n.endswith("_N"): a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb", False)
        elif n != "T_Olho": a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_BC7 if n.startswith(("T_Rosto", "T_Corpo")) else unreal.TextureCompressionSettings.TC_MASKS); a.set_editor_property("srgb", False)
        EL.save_loaded_asset(a, False)
    for nome, tx in (("M_Rosto", "T_Rosto"), ("M_Corpo", "T_Corpo")):
        g = G(nome); g.m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_PREINTEGRATED_SKIN); uv = g.e("TextureCoordinate"); m = g.t(tx + "_M", "LINEAR_COLOR"); pe = g.vc("CorPele", PELES[2]); uv2 = g.hl("return UV*22;", {"UV": (uv, "")}, unreal.CustomMaterialOutputType.CMOT_FLOAT2); no = g.t("T_Tec_Moletom_N", "NORMAL", uv=uv2)
        if tx == "T_Rosto": x = g.t("T_Rosto_X", "LINEAR_COLOR"); c = g.hl("float3 c=saturate(M*2*P); c=lerp(dot(c,float3(.3,.59,.11)),c,.86); c=lerp(c,H,saturate(X.r*.92)); c=lerp(c,H,saturate(X.g*R)); c=lerp(c,H*.8,saturate(X.g*2.6)*T); return lerp(c,H,saturate(X.b*B));", {"M": (m, "RGB"), "P": (pe, ""), "X": (x, "RGB"), "H": (g.vc("CorPelo", PELOS[0]), ""), "R": (g.sc("Raspado", 0), ""), "B": (g.sc("Barba", 0), ""), "T": (g.sc("Touca", 0), "")}); g.o(x, MP.MP_ROUGHNESS, "A")
        else: c = g.hl("float3 c=saturate(M*2*P); return lerp(dot(c,float3(.3,.59,.11)),c,.86);", {"M": (m, "RGB"), "P": (pe, "")}); g.o(g.sc("Rugosidade", .52), MP.MP_ROUGHNESS)
        g.o(c, MP.MP_BASE_COLOR); g.o(g.hl("return C*float3(1.0,.62,.50)*.45;", {"C": (c, "")}), MP.MP_SUBSURFACE_COLOR); g.o(g.sc("Opacidade", .78), MP.MP_OPACITY); g.o(g.sc("Especular", .38), MP.MP_SPECULAR); g.o(g.hl("return normalize(float3(N.xy*.10,N.z));", {"N": (no, "RGB")}), MP.MP_NORMAL); g.fim()
    g = G("M_Olho"); t = g.t("T_Olho"); g.o(t, MP.MP_BASE_COLOR, "RGB"); g.o(g.sc("Rugosidade", .07), MP.MP_ROUGHNESS); g.o(g.sc("Especular", .6), MP.MP_SPECULAR); g.fim()
    for nome in ("M_Cilios", "M_Cabelo"):
        g = G(nome); g.m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); g.m.set_editor_property("two_sided", True); g.m.set_editor_property("dither_opacity_mask", nome == "M_Cabelo"); g.m.set_editor_property("opacity_mask_clip_value", .30); t = g.t("T_Cilios" if nome == "M_Cilios" else "T_Cabelo", "MASKS"); g.o(t, MP.MP_OPACITY_MASK, "R"); pe = g.vc("CorPelo", PELOS[0])
        g.o(g.hl("return H*lerp(.45,1.75,T.g)*lerp(.55,1.1,1-T.b);" if nome == "M_Cabelo" else "return H*.5;", {"H": (pe, ""), "T": (t, "RGB")}), MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .58), MP.MP_ROUGHNESS); g.o(g.sc("Especular", .22), MP.MP_SPECULAR); g.fim()
    for nome, par, cor in (("M_Tecido", "Cor1", (.10, .20, .26)), ("M_Detalhe", "Cor2", (.62, .60, .55))):
        g = G(nome); g.m.set_editor_property("two_sided", True); uv = g.e("TextureCoordinate"); a = g.vc(par, cor); b = g.vc("Cor2" if par == "Cor1" else "Cor1", (.6, .6, .56)); u = g.hl("return UV*E;", {"UV": (uv, ""), "E": (g.sc("Trama", 26), "")}, unreal.CustomMaterialOutputType.CMOT_FLOAT2); n = g.t("T_Tec_Malha_N", "NORMAL", "TexTrama", u); ma = g.e("TextureSample", texture=EL.load_asset("/Game/KM18/Texturas/T_Macro_M"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); g.l(g.hl("return UV*2.3;", {"UV": (uv, "")}, unreal.CustomMaterialOutputType.CMOT_FLOAT2), ma, "UVs")
        c = g.hl("""float3 c=A; float w=0; if(Mo>.5&&Mo<1.5) w=smoothstep(.44,.50,abs(frac(UV.y*Fr)-.5)*2); if(Mo>1.5&&Mo<2.5) w=.5*(smoothstep(.55,.60,abs(frac(UV.y*Fr)-.5)*2)+smoothstep(.55,.60,abs(frac(UV.x*Fr)-.5)*2)); if(Mo>3.5) w=smoothstep(.46,.50,abs(frac(UV.x*Fr*.7)-.5)*2);
c=lerp(A,B,w); if(Mo>2.5&&Mo<3.5){ c*=.72+.75*M.r*M.g*2; float s=abs(abs(UV.x)-.1335); float l=smoothstep(.0016,.0006,abs(s-.004))*step(.42,frac(UV.y*150)); c=lerp(c,float3(.36,.20,.06),l*.85); c*=1-.35*smoothstep(.004,.0,s); } return c*(.90+.20*M.b);""", {"UV": (uv, ""), "A": (a, ""), "B": (b, ""), "M": (ma, "RGB"), "Mo": (g.sc("Modo", 0), ""), "Fr": (g.sc("Frequencia", 14), "")}); g.o(c, MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .86), MP.MP_ROUGHNESS); g.o(g.sc("Especular", .3), MP.MP_SPECULAR); g.o(g.hl("return normalize(float3(N.xy*F,N.z));", {"N": (n, "RGB"), "F": (g.sc("Relevo", .55), "")}), MP.MP_NORMAL); g.fim()
    g = G("M_Fixo"); g.m.set_editor_property("two_sided", True); g.o(g.vc("Cor", (1, 1, 1)), MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .5), MP.MP_ROUGHNESS); g.o(g.sc("Metal", 0), MP.MP_METALLIC); g.fim(); g = G("M_Invisivel"); g.m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); g.o(g.sc("Zero", 0), MP.MP_OPACITY_MASK); g.fim()
    g = G("M_Tranca"); g.m.set_editor_property("two_sided", True); g.o(g.vc("CorPelo", PELOS[0]), MP.MP_BASE_COLOR); g.o(g.sc("Rugosidade", .6), MP.MP_ROUGHNESS); g.o(g.sc("Especular", .25), MP.MP_SPECULAR); g.fim()
    for n, c, r_, me in (("Aviamento", (.42, .41, .39), .35, .8), ("Solado", (.62, .61, .58), .7, 0), ("Dentro", (.018, .018, .02), .8, 0), ("Lente", (.006, .006, .007), .06, 0)): inst(n, "M_Fixo", {"Cor": c}, {"Rugosidade": r_, "Metal": me})
    for p, (tr, r_, mo) in {**{k: ("Malha", .86, 0) for k in CIMA + BAIXO}, **TECIDO}.items():
        for b in ("Tecido", "Detalhe"): inst(f"{b}_{p}", "M_" + b, {}, {"Rugosidade": r_, "Modo": mo if b == "Tecido" else 0}, {"TexTrama": f"T_Tec_{tr}_N"})
    print("materiais ok")
def inst(n, pai, V={}, E_={}, T={}):
    a = cria("MI_" + n, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(a, EL.load_asset(f"{DST}/{pai}")); [ME.set_material_instance_vector_parameter_value(a, k, unreal.LinearColor(*v, 1)) for k, v in V.items()]; [ME.set_material_instance_scalar_parameter_value(a, k, float(v)) for k, v in E_.items()]; [ME.set_material_instance_texture_parameter_value(a, k, EL.load_asset(f"{TX}/{v}")) for k, v in T.items()]; ME.update_material_instance(a); EL.save_loaded_asset(a, False); return a
FIX = {"Corpo": "M_Corpo", "Tronco": "M_Corpo", "Pernas": "M_Corpo", "Pes": "M_Corpo", "Rosto": "M_Rosto", "Olho": "M_Olho", "Cilios": "M_Cilios", "Cabelo": "M_Cabelo", "Tranca": "M_Tranca", **{k: "MI_" + k for k in ("Aviamento", "Solado", "Dentro", "Lente")}}
def importa(corpo):
    so = next((q[3:].split(",") for q in OQUE if q.startswith("so=")), None); fs = [f for f in sorted(glob.glob(f"{RAIZ}/pessoas/SKM_{corpo}_*.fbx")) if not so or os.path.basename(f)[:-4].split("_", 2)[2] in so]; SS = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); tot = 0
    for f in fs:
        n = os.path.basename(f)[:-4]; peca = n.split("_", 2)[2]; t = unreal.AssetImportTask(); t.filename = f; t.destination_path = DST; t.destination_name = n; t.automated = True; t.replace_existing = True; t.save = False; o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.skeleton = SK; o.import_materials = o.import_textures = o.import_animations = o.create_physics_asset = False; d = o.skeletal_mesh_import_data; d.set_editor_property("import_morph_targets", True); d.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS if peca in CABELO or peca == "rosto" else unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS); t.options = o; AT.import_asset_tasks([t]); m = EL.load_asset(f"{DST}/{n}")
        if not isinstance(m, unreal.SkeletalMesh): print("FALHOU", n); continue
        L = list(m.materials)
        for s in L: k = str(s.material_slot_name).split(".")[0].split("_")[0]; s.set_editor_property("material_interface", EL.load_asset(f"{DST}/" + (FIX[k] if k in FIX else f"MI_{k}_{peca}")))
        m.set_editor_property("materials", L); SS.regenerate_lod(m, 4, False, False); EL.save_loaded_asset(m, False); tot += 1; b = m.get_bounds()
        if peca in ("corpo", "rosto", "jeans", "curto"): print(n, "vertices", [SS.get_num_verts(m, i) for i in range(SS.get_lod_count(m))], [str(x.material_slot_name) for x in m.materials], [str(x.get_name()) for x in m.morph_targets], "cm", round(b.origin.z + b.box_extent.z, 1))
    print(corpo, "importadas", tot, "de", len(fs))
if "materiais" in OQUE: materiais()
[importa(c) for c in OQUE if c in CORPOS]
