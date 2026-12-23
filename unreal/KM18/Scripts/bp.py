"""Auxiliares para criar Blueprints editaveis por texto (DSL do BlueprintToolset). Carregado por 04_jogo.py e 05_controle.py."""
import unreal
EL = unreal.EditorAssetLibrary; SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); BF = unreal.SubobjectDataBlueprintFunctionLibrary
_D = unreal.get_default_object(unreal.BlueprintDslToolset); _B = unreal.get_default_object(unreal.BlueprintToolset); JOGO = "/Game/KM18/Jogo"
def novo(nome, pai):
    p = f"{JOGO}/{nome}"
    return EL.load_asset(p) if EL.does_asset_exist(p) else _B.call_method("Create", (JOGO, nome, pai))
def cls(nome): return unreal.load_class(None, f"{JOGO}/{nome}.{nome}_C")
def var(bp, nome, tipo, editavel=False):
    try:
        o = unreal.BlueprintAddVariableOptions()
        if isinstance(tipo, str): _B.call_method("AddVariable", (bp, nome, tipo, o))
        elif isinstance(tipo, unreal.Class) or isinstance(tipo, type): _B.call_method("AddObjectVariable", (bp, nome, tipo, o))
    except Exception as e:
        if "exist" not in str(e).lower(): print("var", nome, str(e)[:200])
    if editavel: unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, nome, True)
def comp(bp, classe, nome, pai=None):
    hs = SO.k2_gather_subobject_data_for_blueprint(bp); ob = {}
    for h in hs:
        o = BF.get_object_for_blueprint(BF.get_data(h), bp)
        if o: ob[str(BF.get_variable_name(BF.get_data(h)))] = (h, o)
    if nome in ob:
        if pai:                                                        # ja existia: se esta sob outro pai (versao antiga do Blueprint), muda de lugar
            irmao = lambda: {str(BF.get_variable_name(BF.get_data(h))): BF.get_parent_handle(BF.get_data(h)) if hasattr(BF, "get_parent_handle") else None for h in SO.k2_gather_subobject_data_for_blueprint(bp)}
            ph = irmao()[nome]; atual = str(BF.get_variable_name(BF.get_data(ph))) if ph else None
            if atual != pai: print("reposiciona", bp.get_name(), nome, atual, "->", pai, SO.attach_subobject(ob[pai][0], ob[nome][0]))
        return ob[nome][1]
    p = unreal.AddNewSubobjectParams(); p.set_editor_property("parent_handle", ob[pai][0] if pai else hs[0]); p.set_editor_property("new_class", classe); p.set_editor_property("blueprint_context", bp); h, err = SO.add_new_subobject(p); SO.rename_subobject(h, unreal.Text(nome)); return BF.get_object_for_blueprint(BF.get_data(h), bp)
def funcao(bp, *nomes):
    for n in nomes:
        if not any(g.get_name() == n for g in _B.call_method("ListGraphs", (bp,))): _B.call_method("AddFunctionGraph", (bp, n, None))
def dsl(bp, texto, escopo=""):
    try: r = _D.call_method("Write", (bp.get_path_name().split(".")[0], texto, escopo)); return r
    except Exception as e: print("DSL", bp.get_name(), escopo, str(e)[:3500]); raise
def compila(bp, tolera=False):                                          # tolera: arvore refeita antes de a logica ser regravada
    try: m = _B.call_method("CompileBlueprint", (bp,))
    except Exception as e:
        if not tolera: raise
        m = [e]
    print(bp.get_name(), "OK" if not m else [str(x)[:400] for x in m]); EL.save_loaded_asset(bp, False); return bp
def esquema(bp, no): return _D.call_method("Schema", (bp.get_path_name().split(".")[0], no))
