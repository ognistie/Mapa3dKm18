"""Logica da interface e do controle. Executar depois de 05_interface.py (usa os auxiliares definidos la)."""
r = EL.load_asset(JOGO + "/WBP_Resultado"); c = EL.load_asset(JOGO + "/BP_Controle"); P = EL.load_asset(JOGO + "/WBP_Painel"); PN = "/Game/KM18/Jogo/WBP_Painel"; RES = "/Game/KM18/Jogo/WBP_Resultado"; RUA = "/Game/KM18/Jogo/BP_Pedestre"; AER = "/Game/KM18/Jogo/BP_CameraAerea"; AMB = "/Game/KM18/Jogo/BP_Ambiente"
# AddYawInput chamado no Tick e descartado pelo PlayerController no fim do mesmo quadro; por isso o giro e aplicado direto.
GIRA = lambda y, p: f"(`self.SetControlRotation` (`KismetMathLibrary.MakeRotator` 0.0 (`KismetMathLibrary.FClamp` (+ {p} (`KismetMathLibrary.NormalizeAxis` (.pitch (`self.GetControlRotation`)))) -55.0 45.0) (+ {y} (.yaw (`self.GetControlRotation`)))))"
var(c, "Painel", cls("WBP_Painel")); compila(c, True)
# assinaturas primeiro: as chamadas cruzadas dependem delas
dsl(c, f"""(fn `Seleciona` (params (Local :type "{LOC} Object Reference")))
(fn `Zoom` (params (Passo :type "Float (double-precision)")))
(fn `Toque` (params (Dedo :type Integer) (Ligado :type Boolean) (X :type "Float (double-precision)") (Y :type "Float (double-precision)")))
(fn `Qualidade` (params (Nivel :type Integer)))"""); compila(c)
dsl(P, f"""(fn `Campo` (params (Texto :type String) (Chave :type String)) (returns (Valor :type String)))
(fn `Mostra` (params (Local :type "{LOC} Object Reference")))
(fn `Modo` (params (Aereo :type Boolean)))
(fn `HoraTexto` (params (H :type "Float (double-precision)")))
(fn `MarcaQualidade` (params (Nivel :type Integer)))
(fn `Clima_Resposta` (params (Corpo :type String) (Ok :type Boolean)))"""); compila(P, True)
dsl(r, f"""(event `self.ReceiveBeginPlay`)""") if False else None
dsl(r, f"""(event `self.Construct`
  (if (`KismetSystemLibrary.IsValid` (`self.Local`))
    (`TextBlock.SetText` (`self.Nome`) (`KismetTextLibrary.Conv_StringToText` (`{LOC}.Nome` (`self.Local`))))
    (`TextBlock.SetText` (`self.Detalhe`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` (`{LOC}.Categoria` (`self.Local`)) "  ·  ") (`{LOC}.Endereco` (`self.Local`)))))))
(event `self.Botao.OnClicked`
  {ctl("Seleciona", "(`self.Local`)")})""", "EventGraph"); compila(r)
dsl(P, f"""(fn `Lista_Atualiza`
  (`PanelWidget.ClearChildren` (`self.Lista`))
  (set `self.Achados` 0)
  (bind Termo (`KismetTextLibrary.Conv_TextToString` (`EditableTextBox.GetText` (`self.Busca`))))
  (if (> (`KismetStringLibrary.Len` Termo) 0)
    (for Ac (`self.Todos`)
      (bind Lo (cast `{LOC}` Ac))
      (bind Alvo (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` {L('Nome')} {L('Categoria')}) (`KismetStringLibrary.Concat_StrStr` {L('Tipo')} {L('Endereco')})))
      (if (and (`KismetStringLibrary.Contains` Alvo Termo false false) (< (`self.Achados`) 30))
        (set `self.Achados` (+ (`self.Achados`) 1))
        (bind It (`|CreateWidget` "{RES}.WBP_Resultado_C" (`self.GetOwningPlayer`)))
        (set `{RES}.Local` It Lo)
        (`PanelWidget.AddChild` (`self.Lista`) It))))
  {VISI('ListaT', '(> (`self.Achados`) 0)')}
  {VISI('Vazio', '(and (> (`KismetStringLibrary.Len` Termo) 0) (== (`self.Achados`) 0))')})
(fn `Mostra`
  {VISI('Ficha', '(`KismetSystemLibrary.IsValid` Local)')}
  (if (`KismetSystemLibrary.IsValid` Local)
    (bind Lo Local)
    {TX('FNome', L('Nome'))} {TX('FCat', L('Categoria'))} {TX('FEnd', L('Endereco'))} {TX('FEntrada', L('Entrada'))}
    {TX('FFonte', f'(`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` {L("Fonte")} ", atualizado em ") {L("Atualizado")})')}
    {TX('FTransp', '"Indisponível. Nenhuma fonte verificada informa linhas ou horários deste ponto."')}
    {VISI('FTranspG', f'(`KismetStringLibrary.Contains` {L("Categoria")} "Ônibus" false false)')}))
(fn `MarcaQualidade`
  (`Widget.SetRenderOpacity` (`self.Q1`) (select `bool` (== Nivel 0) :`true` 1.0 :`false` 0.45))
  (`Widget.SetRenderOpacity` (`self.Q2`) (select `bool` (== Nivel 1) :`true` 1.0 :`false` 0.45))
  (`Widget.SetRenderOpacity` (`self.Q3`) (select `bool` (== Nivel 2) :`true` 1.0 :`false` 0.45)))
(fn `DicaToque` {TX('Dica', '"Toque à esquerda: andar   Arraste à direita: olhar   Toque num ponto: abrir local"')})
(fn `Modo`
  (`Widget.SetRenderOpacity` (`self.BRua`) (select `bool` Aereo :`true` 0.45 :`false` 1.0))
  (`Widget.SetRenderOpacity` (`self.BAerea`) (select `bool` Aereo :`true` 1.0 :`false` 0.45))
  {TX('Dica', '(select `bool` Aereo :`true` "Arraste para girar   Roda: zoom   WASD: mover   V: rua" :`false` "WASD: andar   Shift: correr   Arraste: olhar   E: local próximo   V: vista aérea")')})
(fn `HoraTexto`
  (bind Hh (`KismetMathLibrary.FFloor` H)) (bind Mm (`KismetMathLibrary.FFloor` (* (- H (`KismetMathLibrary.Conv_IntToDouble` Hh)) 60.0)))
  {TX('HoraT', '(`KismetStringLibrary.Left` (`KismetStringLibrary.TimeSecondsToString` (`KismetMathLibrary.Conv_IntToDouble` (+ (* Hh 60) Mm))) 5)')}
  (`Slider.SetValue` (`self.Hora`) H))
(fn `Campo`
  (bind (_a Dir Ok1) (`KismetStringLibrary.Split` Texto Chave))
  (bind (Esq _b Ok2) (`KismetStringLibrary.Split` Dir ","))
  (return (select `bool` Ok1 :`true` Esq :`false` "")))
(fn `Clima_Resposta`
  (bind (_x Atual Tem) (`KismetStringLibrary.Split` Corpo "\\"current\\":{{"))
  (bind Tmp (`self.Campo` Atual "\\"temperature_2m\\":"))
  (if (and Ok (and Tem (`KismetStringLibrary.IsNumeric` Tmp)))
    (bind Cod (`KismetStringLibrary.Conv_StringToInt` (`self.Campo` Atual "\\"weather_code\\":")))
    (bind Quando (`KismetMathLibrary.Add_DateTimeTimespan` (`KismetMathLibrary.FromUnixTimestamp` (`KismetStringLibrary.Conv_StringToInt64` (`self.Campo` Atual "\\"time\\":"))) (`KismetMathLibrary.FromHours` -3.0)))
    {TX('Temp', '(`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` (`KismetStringLibrary.Conv_StringToDouble` Tmp))) "°")')}
    {TX('Ceu', '(select `bool` (== Cod 0) :`true` "Céu limpo" :`false` (select `bool` (<= Cod 3) :`true` "Nublado" :`false` (select `bool` (<= Cod 48) :`true` "Nevoeiro" :`false` (select `bool` (>= Cod 95) :`true` "Trovoada" :`false` "Chuva"))))')}
    {TX('ClimaF', '(`KismetStringLibrary.Concat_StrStr` "Open-Meteo, dado das " (`KismetStringLibrary.Left` (`KismetMathLibrary.DateTimeToString` Quando "%H:%M") 5))' if False else '(`KismetStringLibrary.Concat_StrStr` "Open-Meteo, dado de " (`KismetStringLibrary.Left` (`KismetStringLibrary.TimeSecondsToString` (`KismetMathLibrary.Conv_IntToDouble` (+ (* (`KismetMathLibrary.GetHour` Quando) 60) (`KismetMathLibrary.GetMinute` Quando)))) 5))')}
    (else {TX('Temp', '"--"')} {TX('Ceu', '"Tempo indisponível"')} {TX('ClimaF', '"Open-Meteo não respondeu. Nova tentativa em 10 min"')})))"""); compila(P, True)
URL = "https://api.open-meteo.com/v1/forecast?latitude=-23.529&longitude=-46.7988&current=temperature_2m,weather_code,is_day&timezone=America%2FSao_Paulo&timeformat=unixtime&forecast_days=1"
def hora(h): return f"(bind Cx (cast `{CTL}` (`self.GetOwningPlayer`)))\n (`{AMB}.AplicaHora` (`{CTL}.Ambiente` Cx) {h}) (`self.HoraTexto` {h})"
dsl(P, f"""(event `self.Construct`
  (bind As (`GameplayStatics.GetAllActorsOfClass` "{LOC}.BP_Local_C"))
  (set `self.Todos` As)
  (`self.Lista_Atualiza`) (`self.Mostra` null) (`self.Modo` false)
  (`KismetSystemLibrary.K2_SetTimer` self "PedeClima" 600.0 true)
  (`self.PedeClima`))
(event `PedeClima`
  (bind Pedido (`HttpRequestProxyObject.CreateHttpRequestProxyObject` "{URL}" "GET" _ ""))
  (add `HttpRequestProxyObject.OnRequestComplete` Pedido (delegate `ClimaChegou`)))
(event `ClimaChegou`
  (params (Response :type String) (bSuccessful :type Boolean) (OutHeader :type "HttpHeader Structure"))
  (`self.Clima_Resposta` Response bSuccessful))
(event `self.Busca.OnTextChanged` (`self.Lista_Atualiza`))
(event `self.Fechar.OnClicked` {ctl('Seleciona', 'null')})
(event `self.Ir.OnClicked` {ctl('IrAte')})
(event `self.BRua.OnClicked` (bind Cr (cast `{CTL}` (`self.GetOwningPlayer`))) (if (`{CTL}.ModoAereo` Cr) (`{CTL}.Alterna` Cr)))
(event `self.BAerea.OnClicked` (bind Cr (cast `{CTL}` (`self.GetOwningPlayer`))) (if (not (`{CTL}.ModoAereo` Cr)) (`{CTL}.Alterna` Cr)))
(event `self.Hora.OnValueChanged` (params (Value)) (bind Cx (cast `{CTL}` (`self.GetOwningPlayer`))) (`{AMB}.AplicaHora` (`{CTL}.Ambiente` Cx) Value) (`self.HoraTexto` Value))
(event `self.HDia.OnClicked` {hora('13.5')}) (event `self.HTarde.OnClicked` {hora('18.35')}) (event `self.HNoite.OnClicked` {hora('20.5')})
(event `self.Q1.OnClicked` {ctl('Qualidade', '0')}) (event `self.Q2.OnClicked` {ctl('Qualidade', '1')}) (event `self.Q3.OnClicked` {ctl('Qualidade', '2')})""", "EventGraph"); compila(P)
CV = lambda s: f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{s}")'
dsl(c, f"""(fn `Seleciona`
  (if (`KismetSystemLibrary.IsValid` (`self.Alvo`)) (set `{LOC}.Selecionado` (`self.Alvo`) false))
  (set `self.Alvo` Local)
  (if (`KismetSystemLibrary.IsValid` Local) (set `{LOC}.Selecionado` Local true)
    (if (`self.ModoAereo`) (set `{AER}.Destino` (`self.Aerea`) (`Actor.K2_GetActorLocation` Local)) (set `{AER}.BracoAlvo` (`self.Aerea`) 5200.0)))
  (`{PN}.Mostra` (`self.Painel`) Local))
(fn `Alterna`
  (set `self.ModoAereo` (not (`self.ModoAereo`)))
  (bind Antigo (`self.K2_GetPawn`))
  (if (`self.ModoAereo`)
    (`Actor.K2_SetActorLocation` (`self.Aerea`) (`Actor.K2_GetActorLocation` (`self.Rua`)) false true)
    (set `{AER}.Destino` (`self.Aerea`) (`Actor.K2_GetActorLocation` (`self.Rua`)))
    (`self.Possess` (`self.Aerea`))
    (`self.SetControlRotation` (`KismetMathLibrary.MakeRotator` 0.0 -38.0 (.yaw (`self.GetControlRotation`))))
    (set `PlayerCameraManager.ViewPitchMin` (`self.PlayerCameraManager`) -88.0) (set `PlayerCameraManager.ViewPitchMax` (`self.PlayerCameraManager`) -9.0)
    (else
      (`self.Possess` (`self.Rua`))
      (set `PlayerCameraManager.ViewPitchMin` (`self.PlayerCameraManager`) -55.0) (set `PlayerCameraManager.ViewPitchMax` (`self.PlayerCameraManager`) 45.0)
      (`self.SetControlRotation` (`KismetMathLibrary.MakeRotator` 0.0 -6.0 (.yaw (`self.GetControlRotation`))))))
  (bind Nova (`self.K2_GetPawn`))
  (`self.SetViewTargetWithBlend` Antigo 0.0)
  (`self.SetViewTargetWithBlend` Nova 1.1 "VTBlend_EaseInOut" 2.5)
  (`{PN}.Modo` (`self.Painel`) (`self.ModoAereo`)))
(fn `IrAte`
  (if (`KismetSystemLibrary.IsValid` (`self.Alvo`))
    (bind Pt (+ (`Actor.K2_GetActorLocation` (`self.Alvo`)) (+ (`KismetMathLibrary.Multiply_VectorFloat` (`Actor.GetActorForwardVector` (`self.Alvo`)) 330.0) (`KismetMathLibrary.MakeVector` 0.0 0.0 150.0))))
    (`Actor.K2_SetActorLocation` (`self.Rua`) Pt false true)
    (if (`self.ModoAereo`) (`self.Alterna`))
    (`Actor.K2_SetActorRotation` (`self.Rua`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (+ 180.0 (.yaw (`Actor.K2_GetActorRotation` (`self.Alvo`))))) true)
    (`self.SetControlRotation` (`KismetMathLibrary.MakeRotator` 0.0 4.0 (+ 150.0 (.yaw (`Actor.K2_GetActorRotation` (`self.Alvo`))))))))
(fn `Zoom`
  (if (`self.ModoAereo`)
    (set `{AER}.BracoAlvo` (`self.Aerea`) (`KismetMathLibrary.FClamp` (* (`{AER}.BracoAlvo` (`self.Aerea`)) (+ 1.0 (* Passo 0.16))) 1800.0 42000.0))
    (else (set `{RUA}.BracoAlvo` (`self.Rua`) (`KismetMathLibrary.FClamp` (+ (`{RUA}.BracoAlvo` (`self.Rua`)) (* Passo 45.0)) 120.0 700.0)))))
(fn `Toque`
  (bind (Lx Ly) (`self.GetViewportSize`))
  (bind Larg (`KismetMathLibrary.Conv_IntToDouble` Lx))
  (bind Antes (select `bool` (== Dedo 1) :`true` (`self.ToqueAntes1`) :`false` (`self.ToqueAntes2`)))
  (bind Ix (select `bool` (== Dedo 1) :`true` (`self.ToqueIniX1`) :`false` (`self.ToqueIniX2`)))
  (bind Iy (select `bool` (== Dedo 1) :`true` (`self.ToqueIniY1`) :`false` (`self.ToqueIniY2`)))
  (bind Ux (select `bool` (== Dedo 1) :`true` (`self.ToqueUltX1`) :`false` (`self.ToqueUltX2`)))
  (bind Uy (select `bool` (== Dedo 1) :`true` (`self.ToqueUltY1`) :`false` (`self.ToqueUltY2`)))
  (if (and Ligado Antes)
    (if (< Ix (* Larg 0.42))
      (bind Rot (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`self.GetControlRotation`))))
      (bind Ex (`KismetMathLibrary.FClamp` (/ (- X Ix) (* Larg 0.07)) -1.0 1.0))
      (bind Ey (`KismetMathLibrary.FClamp` (/ (- Iy Y) (* Larg 0.07)) -1.0 1.0))
      (bind Dir (+ (`KismetMathLibrary.Multiply_VectorFloat` (`KismetMathLibrary.GetRightVector` Rot) Ex) (`KismetMathLibrary.Multiply_VectorFloat` (`KismetMathLibrary.GetForwardVector` Rot) Ey)))
      (if (`self.ModoAereo`)
        (set `{AER}.Destino` (`self.Aerea`) (+ (`{AER}.Destino` (`self.Aerea`)) (`KismetMathLibrary.Multiply_VectorFloat` Dir (* (`{AER}.BracoAlvo` (`self.Aerea`)) (* 0.9 (`GameplayStatics.GetWorldDeltaSeconds`))))))
        (else (`Pawn.AddMovementInput` (`self.Rua`) Dir 1.0 false)))
      (else
        {GIRA('(* (/ (- X Ux) Larg) 120.0)', '(* (/ (- Uy Y) Larg) 80.0)')})))
  (if (== Dedo 1)
    (if (not Antes) (set `self.ToqueIniX1` X) (set `self.ToqueIniY1` Y))
    (set `self.ToqueUltX1` X) (set `self.ToqueUltY1` Y) (set `self.ToqueAntes1` Ligado)
    (else
      (if (not Antes) (set `self.ToqueIniX2` X) (set `self.ToqueIniY2` Y))
      (set `self.ToqueUltX2` X) (set `self.ToqueUltY2` Y) (set `self.ToqueAntes2` Ligado)))
  (if (and Ligado (not (`self.ToqueUsado`)))
    (set `self.ToqueUsado` true)
    (`{PN}.DicaToque` (`self.Painel`))))
(fn `Qualidade`
  (if (`KismetSystemLibrary.IsValid` (`self.Painel`)) (`{PN}.MarcaQualidade` (`self.Painel`) Nivel))
  (switch `int` Nivel
    (:`0` {CV('sg.ShadowQuality 1')} {CV('sg.GlobalIlluminationQuality 1')} {CV('sg.ReflectionQuality 1')} {CV('sg.PostProcessQuality 1')} {CV('r.ScreenPercentage 50')})
    (:`1` {CV('sg.ShadowQuality 2')} {CV('sg.GlobalIlluminationQuality 2')} {CV('sg.ReflectionQuality 2')} {CV('sg.PostProcessQuality 2')} {CV('r.ScreenPercentage 60')})
    (:`2` {CV('sg.ShadowQuality 3')} {CV('sg.GlobalIlluminationQuality 3')} {CV('sg.ReflectionQuality 3')} {CV('sg.PostProcessQuality 3')} {CV('r.ScreenPercentage 75')})))"""); compila(c)
dsl(c, f"""(event `self.ReceiveBeginPlay`
  (set `self.Rua` (cast `{RUA}` (`GameplayStatics.GetActorOfClass` "{RUA}.BP_Pedestre_C") :!pure true))
  (set `self.Aerea` (cast `{AER}` (`GameplayStatics.GetActorOfClass` "{AER}.BP_CameraAerea_C") :!pure true))
  (set `self.Ambiente` (cast `{AMB}` (`GameplayStatics.GetActorOfClass` "{AMB}.BP_Ambiente_C") :!pure true))
  (`EnhancedInputSubsystemInterface.AddMappingContext` (subsystem `EnhancedInputLocalPlayerSubsystem`) "/Game/Input/IMC_Default.IMC_Default" 0 (struct))
  (`KismetSystemLibrary.ExecuteConsoleCommand` "DisableAllScreenMessages")
  (set `self.bShowMouseCursor` true)
  (set `PlayerCameraManager.ViewPitchMin` (`self.PlayerCameraManager`) -55.0) (set `PlayerCameraManager.ViewPitchMax` (`self.PlayerCameraManager`) 45.0)
  (`self.Qualidade` 1)
  (bind Pn (`|CreateWidget` "{PN}.WBP_Painel_C" self))
  (set `self.Painel` Pn) (`UserWidget.AddToViewport` Pn 0)
  (`{PN}.MarcaQualidade` Pn 1)
  (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` self Pn "DoNotLock" false))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (`KismetSystemLibrary.IsValid` (`self.Rua`)) (set `{RUA}.Correndo` (`self.Rua`) (`self.IsInputKeyDown` (struct :`KeyName` "LeftShift"))))
  (bind (Tx1 Ty1 On1) (`self.GetInputTouchState` "Touch1"))
  (bind (Tx2 Ty2 On2) (`self.GetInputTouchState` "Touch2"))
  (`self.Toque` 1 On1 Tx1 Ty1) (`self.Toque` 2 On2 Tx2 Ty2)
  (if (and (`self.Girando`) (and (not On1) (not On2)))
    (bind (Dx Dy) (`self.GetInputMouseDelta`))
    {GIRA('(* Dx 2.2)', '(* Dy 2.2)')}))
(event `EnhancedInput|/Game/Input/Actions/IA_Look` (:`Triggered` (bind (ActionValue_X ActionValue_Y) (`KismetMathLibrary.BreakVector2D` ActionValue)) (`self.AddYawInput` ActionValue_X) (`self.AddPitchInput` ActionValue_Y)))
(event `Key|LeftMouseButton` (:`Pressed`
    (set `self.Girando` true)
    (bind (Hit Achou) (`self.GetHitResultUnderCursorByChannel` "TraceTypeQuery1" false))
    (if Achou
      (bind (_h1 _h2 _h3 _h4 _h5 _h6 _h7 _h8 _h9 Ator) (`GameplayStatics.BreakHitResult` Hit))
      (cast `{LOC}` Ator (:`then` (`self.Seleciona` _asbp_local)) (:`CastFailed`))))
  (:`Released` (set `self.Girando` false)))
(event `Key|RightMouseButton` (:`Pressed` (set `self.Girando` true)) (:`Released` (set `self.Girando` false)))
(event `Key|MouseScrollUp` (:`Pressed` (`self.Zoom` -1.0))) (event `Key|MouseScrollDown` (:`Pressed` (`self.Zoom` 1.0)))
(event `Key|V` (:`Pressed` (`self.Alterna`)))
(event `Key|E` (:`Pressed`
    (bind (_dd Perto) (`GameplayStatics.FindNearestActor` (`Actor.K2_GetActorLocation` (`self.Rua`)) (`{PN}.Todos` (`self.Painel`))))
    (cast `{LOC}` Perto (:`then` (`self.Seleciona` _asbp_local)) (:`CastFailed`))))""", "EventGraph"); compila(c)
g = novo("BP_Modo", unreal.GameModeBase); d = _B.call_method("GetDefaultObject", (g,)); d.set_editor_property("player_controller_class", cls("BP_Controle")); d.set_editor_property("default_pawn_class", cls("BP_Pedestre")); compila(g)
