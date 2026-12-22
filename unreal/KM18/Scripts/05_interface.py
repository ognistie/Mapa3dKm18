"""Interface UMG (identidade compartilhada com o site: verde-tinta, papel e ambar) e controle do jogador."""
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Scripts/bp.py", encoding="utf-8").read())
W = unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem); F, B, I, S = "Float (double-precision)", "Boolean", "Integer", "String"
def lin(h, a=1.): f = lambda i: ((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16) / 255 / 12.92; return unreal.LinearColor(f(0), f(2), f(4), a)
TINTA, PAPEL, SUAVE, AMBAR, LINHA = "0F1716", "F5F6F2", "A3B3AE", "E8B04A", "FFFFFF"
SC = lambda c: unreal.SlateColor(c)
def caixa(cor, raio=12., borda=None):
    b = unreal.SlateBrush(); b.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX); b.set_editor_property("tint_color", SC(cor)); o = unreal.SlateBrushOutlineSettings(); o.set_editor_property("corner_radii", unreal.Vector4(raio, raio, raio, raio)); o.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.FIXED_RADIUS); o.set_editor_property("color", SC(borda or unreal.LinearColor(0, 0, 0, 0))); o.set_editor_property("width", 1. if borda else 0.); b.set_editor_property("outline_settings", o); return b
def fonte(t, peso="Regular"): f = unreal.SlateFontInfo(); f.set_editor_property("font_object", EL.load_asset("/Engine/EngineFonts/Roboto")); f.set_editor_property("typeface_font_name", peso); f.set_editor_property("size", t); return f
def estilo(bg, hov, pre, raio=8.):
    s = unreal.ButtonStyle()
    for k, c in (("normal", bg), ("hovered", hov), ("pressed", pre), ("disabled", bg)): s.set_editor_property(k, caixa(c, raio))
    s.set_editor_property("normal_padding", unreal.Margin(0, 0, 0, 0)); s.set_editor_property("pressed_padding", unreal.Margin(0, 1, 0, 0)); return s
FANT = estilo(unreal.LinearColor(1, 1, 1, .0), unreal.LinearColor(1, 1, 1, .07), unreal.LinearColor(1, 1, 1, .12)); LEVE = estilo(unreal.LinearColor(1, 1, 1, .06), unreal.LinearColor(1, 1, 1, .12), unreal.LinearColor(1, 1, 1, .18)); FORTE = estilo(lin(AMBAR), lin("F2C46C"), lin("CF9834"))
H = {"e": unreal.HorizontalAlignment.H_ALIGN_LEFT, "c": unreal.HorizontalAlignment.H_ALIGN_CENTER, "d": unreal.HorizontalAlignment.H_ALIGN_RIGHT, "f": unreal.HorizontalAlignment.H_ALIGN_FILL}; VA = {"t": unreal.VerticalAlignment.V_ALIGN_TOP, "c": unreal.VerticalAlignment.V_ALIGN_CENTER, "b": unreal.VerticalAlignment.V_ALIGN_BOTTOM, "f": unreal.VerticalAlignment.V_ALIGN_FILL}
class Tela:
    def __init__(s, nome):
        p = f"{JOGO}/{nome}"; s.novo = not EL.does_asset_exist(p); s.bp = W.create_widget_blueprint(JOGO, nome, unreal.UserWidget) if s.novo else EL.load_asset(p); s.n = {}
        for i in reversed(W.get_widgets(s.bp).get_editor_property("widgets")): W.remove_widget(s.bp, i.get_editor_property("widget"))
    def add(s, c, nome, pai=None, pad=None, h=None, v=None, enche=None, varia=False, ancora=None, pos=None, tam=None, alin=None, auto=True, **k):
        i = W.create_and_add_widget(s.bp, c, nome, s.n.get(pai)); w = i.get_editor_property("widget"); sl = i.get_editor_property("slot"); s.n[nome] = w
        for a, x in k.items(): w.set_editor_property(a, x)
        if sl:
            if ancora: d = sl.get_editor_property("layout_data"); d.set_editor_property("anchors", unreal.Anchors(unreal.Vector2D(*ancora[:2]), unreal.Vector2D(*ancora[2:]))); d.set_editor_property("alignment", unreal.Vector2D(*(alin or ancora[:2]))); d.set_editor_property("offsets", unreal.Margin(pos[0], pos[1], *(tam or (100, 40)))); sl.set_editor_property("layout_data", d); sl.set_editor_property("auto_size", auto)
            if pad is not None: sl.set_editor_property("padding", unreal.Margin(*pad))
            if h: sl.set_editor_property("horizontal_alignment", H[h])
            if v: sl.set_editor_property("vertical_alignment", VA[v])
            if enche is not None: z = unreal.SlateChildSize(); z.set_editor_property("size_rule", unreal.SlateSizeRule.FILL); z.set_editor_property("value", enche); sl.set_editor_property("size", z)
        W.toggle_widget_as_variable(s.bp, w, varia); return w
    def txt(s, nome, t, pai, tam=11, cor=PAPEL, peso="Regular", quebra=False, **k):
        w = s.add(unreal.TextBlock, nome, pai, **k); w.set_editor_property("text", t); w.set_editor_property("font", fonte(tam, peso)); w.set_editor_property("color_and_opacity", SC(lin(cor))); w.set_editor_property("auto_wrap_text", quebra); return w
    def bot(s, nome, t, pai, est=None, cor=PAPEL, tam=11, pd=(12, 7, 12, 7), **k):
        w = s.add(unreal.Button, nome, pai, varia=True, **k); w.set_editor_property("widget_style", est or FANT); s.txt(nome + "_T", t, nome, tam, cor, "Medium", pad=pd, h="c", v="c", varia=True); return w
    def painel(s, nome, pai, dentro=(14, 12, 14, 12), raio=12., **k): w = s.add(unreal.Border, nome, pai, **k); w.set_editor_property("background", caixa(lin(TINTA, .90), raio, unreal.LinearColor(1, 1, 1, .09))); w.set_editor_property("padding", unreal.Margin(*dentro)); return w
VB, HB, SB, CP = unreal.VerticalBox, unreal.HorizontalBox, unreal.SizeBox, unreal.CanvasPanel; VIS = unreal.SlateVisibility
# ---- item de resultado
r = Tela("WBP_Resultado"); r.add(unreal.Button, "Botao", varia=True).set_editor_property("widget_style", FANT); r.add(VB, "V", "Botao", pad=(12, 8, 12, 8), h="f"); r.txt("Nome", "Local", "V", 11.5, PAPEL, "Medium", varia=True); r.txt("Detalhe", "Categoria", "V", 9, SUAVE, pad=(0, 2, 0, 0), varia=True)
var(r.bp, "Local", cls("BP_Local"), True); compila(r.bp, True)
# ---- controle (esqueleto antes, para as referencias cruzadas)
c = novo("BP_Controle", unreal.PlayerController); [var(c, *x) for x in (("Rua", cls("BP_Pedestre")), ("Aerea", cls("BP_CameraAerea")), ("Ambiente", cls("BP_Ambiente")), ("Alvo", cls("BP_Local")), ("ModoAereo", B), ("Girando", B), ("Mapeou", B), ("ToqueUsado", B), ("ToqueAntes1", B), ("ToqueAntes2", B), *[(f"Toque{e}{k}{i}", F) for e in ("Ini", "Ult") for k in "XY" for i in (1, 2)])]; funcao(c, "Seleciona", "Alterna", "IrAte", "Zoom", "Qualidade", "Toque"); compila(c, True)
# ---- painel principal
t = Tela("WBP_Painel"); t.add(CP, "Raiz")
t.painel("Esq", "Raiz", (6, 6, 6, 6), ancora=(0, 0, 0, 0), pos=(24, 24)); t.add(SB, "EsqT", "Esq", width_override=332., override_width_override=True) if False else t.add(SB, "EsqT", "Esq"); t.n["EsqT"].set_width_override(332.); t.add(VB, "EsqV", "EsqT"); t.add(HB, "Marca", "EsqV", pad=(10, 6, 8, 8)); t.txt("Km", "KM 18", "Marca", 17, PAPEL, "Bold", v="c"); t.txt("Sub", "Osasco · Olavo Bilac", "Marca", 9.5, SUAVE, v="c", pad=(10, 3, 0, 0), enche=1.)
t.add(unreal.EditableTextBox, "Busca", "EsqV", varia=True, pad=(4, 0, 4, 4), hint_text="Buscar comércio, serviço ou rua"); es = t.n["Busca"].get_editor_property("widget_style")
for k in ("background_image_normal", "background_image_hovered", "background_image_read_only"): es.set_editor_property(k, caixa(unreal.LinearColor(1, 1, 1, .06), 8.))
es.set_editor_property("background_image_focused", caixa(unreal.LinearColor(1, 1, 1, .08), 8., lin(AMBAR, .8))); es.set_editor_property("padding", unreal.Margin(12, 9, 12, 9)); es.set_editor_property("foreground_color", SC(lin(PAPEL))); es.set_editor_property("focused_foreground_color", SC(lin(PAPEL))); ts = es.get_editor_property("text_style"); ts.set_editor_property("font", fonte(11)); ts.set_editor_property("color_and_opacity", SC(lin(PAPEL))); es.set_editor_property("text_style", ts); t.n["Busca"].set_editor_property("widget_style", es)
t.add(SB, "ListaT", "EsqV", varia=True); t.n["ListaT"].set_max_desired_height(360.); t.add(unreal.ScrollBox, "Lista", "ListaT", varia=True); t.txt("Vazio", "Nenhum local do catálogo corresponde à busca.", "EsqV", 10, SUAVE, pad=(12, 6, 12, 10), varia=True, quebra=True)
# clima
t.painel("Clima", "Raiz", (14, 9, 14, 10), ancora=(1, 0, 1, 0), pos=(-24, 24)); t.add(HB, "ClimaH", "Clima"); t.txt("Temp", "--", "ClimaH", 18, PAPEL, "Medium", varia=True, v="c"); t.add(VB, "ClimaV", "ClimaH", pad=(12, 0, 0, 0), v="c"); t.txt("Ceu", "Consultando o tempo", "ClimaV", 10.5, PAPEL, varia=True); t.txt("ClimaF", "Open-Meteo", "ClimaV", 8.5, SUAVE, varia=True, pad=(0, 2, 0, 0))
# ficha contextual
t.painel("Ficha", "Raiz", (18, 16, 18, 18), ancora=(1, 0, 1, 0), pos=(-24, 100), varia=True); t.add(SB, "FichaT", "Ficha"); t.n["FichaT"].set_width_override(316.); t.add(VB, "FV", "FichaT"); t.add(HB, "FH", "FV"); t.txt("FCat", "Comércio", "FH", 9.5, AMBAR, "Medium", varia=True, enche=1., v="c"); t.bot("Fechar", "Fechar", "FH", tam=9.5, cor=SUAVE, pd=(8, 4, 8, 4))
t.txt("FNome", "Local", "FV", 17, PAPEL, "Medium", True, varia=True, pad=(0, 6, 0, 2)); t.txt("FEnd", "Endereço", "FV", 10.5, SUAVE, quebra=True, varia=True, pad=(0, 0, 0, 12))
for k, rot in (("FTransp", "Linhas e horários"), ("FEntrada", "Entrada"), ("FFonte", "Fonte")): t.add(VB, k + "G", "FV", pad=(0, 0, 0, 10), varia=True); t.txt(k + "R", rot, k + "G", 9, SUAVE); t.txt(k, "", k + "G", 10.5, PAPEL, quebra=True, varia=True, pad=(0, 2, 0, 0))
t.bot("Ir", "Ir até lá", "FV", FORTE, TINTA, pad=(0, 4, 0, 0), h="f")
# barra inferior
t.painel("Barra", "Raiz", (8, 8, 8, 8), ancora=(.5, 1, .5, 1), pos=(0, -24)); t.add(HB, "BH", "Barra"); t.bot("BRua", "Rua", "BH", LEVE, v="c"); t.bot("BAerea", "Aérea", "BH", LEVE, v="c", pad=(4, 0, 0, 0))
t.txt("HoraT", "15:36", "BH", 13, PAPEL, "Medium", varia=True, v="c", pad=(22, 0, 12, 0)); t.add(SB, "HoraS", "BH", v="c"); t.n["HoraS"].set_width_override(230.); sl = t.add(unreal.Slider, "Hora", "HoraS", varia=True); sl.set_editor_property("min_value", 0.); sl.set_editor_property("max_value", 23.98); sl.set_editor_property("value", 15.6); st = sl.get_editor_property("widget_style"); bt = caixa(lin(AMBAR), 8.); bt.set_editor_property("image_size", unreal.Vector2D(16, 16)); [st.set_editor_property(k, bt) for k in ("normal_thumb_image", "hovered_thumb_image")]; [st.set_editor_property(k, caixa(unreal.LinearColor(1, 1, 1, .22), 2.)) for k in ("normal_bar_image", "hovered_bar_image")]; st.set_editor_property("bar_thickness", 4.); sl.set_editor_property("widget_style", st)
for n, x in (("HDia", "Dia"), ("HTarde", "Entardecer"), ("HNoite", "Noite")): t.bot(n, x, "BH", tam=10.5, v="c", pad=(8 if n == "HDia" else 0, 0, 0, 0), pd=(9, 7, 9, 7))
t.txt("QT", "Gráficos", "BH", 9.5, SUAVE, v="c", pad=(18, 0, 6, 0))
for n, x in (("Q1", "Leve"), ("Q2", "Médio"), ("Q3", "Alto")): t.bot(n, x, "BH", LEVE, tam=10.5, v="c", pd=(9, 7, 9, 7))
t.txt("Dica", "", "Raiz", 9.5, "DDE4E0", ancora=(0, 1, 0, 1), pos=(26, -26), varia=True); t.txt("Nota", "Fachadas, veículos e pessoas são simulados. Base: OpenStreetMap, Overture Maps, Google Open Buildings e Meta/WRI", "Raiz", 8.5, "DDE4E0", ancora=(1, 1, 1, 1), pos=(-26, -6))
for n in ("Dica", "Nota"): t.n[n].set_editor_property("shadow_offset", unreal.Vector2D(0, 1)); t.n[n].set_editor_property("shadow_color_and_opacity", unreal.LinearColor(0, 0, 0, .75))
P=t.bp; [var(P, *x) for x in (("Todos", "Array of Actor Object Reference"), ("Achados", I))]; funcao(P, "Lista_Atualiza", "Mostra", "Modo", "Campo", "Clima_Resposta", "HoraTexto", "MarcaQualidade", "DicaToque"); compila(P, True)
CTL = "/Game/KM18/Jogo/BP_Controle"; LOC = "/Game/KM18/Jogo/BP_Local"
def ctl(f, *a): return f"(bind Ct (cast `{CTL}` (`self.GetOwningPlayer`)))\n (`{CTL}.{f}` Ct {' '.join(a)})"
TX = lambda w, v: f"(`TextBlock.SetText` (`self.{w}`) (`KismetTextLibrary.Conv_StringToText` {v}))"; VISI = lambda w, cond: f'(`Widget.SetVisibility` (`self.{w}`) (select `bool` {cond} :`true` "Visible" :`false` "Collapsed" :!type "ESlateVisibility Enum"))'; L = lambda k: f"(`{LOC}.{k}` Lo)"
