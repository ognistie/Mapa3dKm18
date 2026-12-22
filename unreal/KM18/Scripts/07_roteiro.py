"""Roteiro de validacao: so roda com -Roteiro na linha de comando. Anda, alterna camera, seleciona local, muda a hora, fotografa (com UI) e grava CSV de desempenho."""
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Scripts/bp.py", encoding="utf-8").read())
b = novo("BP_Roteiro", unreal.Actor); var(b, "Andando", "Boolean"); var(b, "Inicio", "Vector Structure"); var(b, "Volta", "Boolean"); var(b, "Trilha", cls("BP_Rota")); CT = "/Game/KM18/Jogo/BP_Controle"; var(b, "Ct", cls("BP_Controle")); compila(b)
D = lambda s: f"(`KismetSystemLibrary.Delay` {float(s)})"; X = lambda c: f'(`KismetSystemLibrary.ExecuteConsoleCommand` "{c}")'; FOTO = lambda n: X(f"shot showui filename={n}") + D(1.5); K = "(`self.Ct`)"
AMB = "/Game/KM18/Jogo/BP_Ambiente"; H = lambda h: f"(`{AMB}.AplicaHora` (`{CT}.Ambiente` {K}) {h}) (`/Game/KM18/Jogo/WBP_Painel.HoraTexto` (`{CT}.Painel` {K}) {h})"
VIRA = lambda p, y: f"(`Controller.SetControlRotation` {K} (`KismetMathLibrary.MakeRotator` 0.0 {float(p)} {float(y)}))"
dsl(b, f"""(event `self.ReceiveBeginPlay`
  (bind Linha (`KismetSystemLibrary.GetCommandLine`))
  (if (`KismetSystemLibrary.ParseParam` Linha "Roteiro")
    {D(1)}
    (set `self.Ct` (cast `{CT}` (`GameplayStatics.GetPlayerController` 0) :!pure true))
    (set `self.Inicio` (`Actor.K2_GetActorLocation` (`{CT}.Rua` {K}))) {D(30)} {VIRA(-5, -6)} {D(2)} {FOTO('r01_rua_parada')}
    {X('csvprofile start')} (set `self.Andando` true) {D(15)} {X('csvprofile stop')} {FOTO('r02_rua_andando')} (set `self.Andando` false) {D(1)}
    (`{CT}.Alterna` {K}) {D(9)} {FOTO('r03_aerea')} {X('csvprofile start')} {D(12)} {X('csvprofile stop')}
    (`{CT}.Seleciona` {K} (cast `/Game/KM18/Jogo/BP_Local` (`GameplayStatics.GetActorOfClass` "/Game/KM18/Jogo/BP_Local.BP_Local_C") :!pure true)) {D(5)} {FOTO('r04_aerea_local')}
    (`{CT}.IrAte` {K}) {D(6)} {FOTO('r05_rua_local')} (`{CT}.Seleciona` {K} null)
    (`EditableTextBox.SetText` (`/Game/KM18/Jogo/WBP_Painel.Busca` (`{CT}.Painel` {K})) (`KismetTextLibrary.Conv_StringToText` "drog")) (`/Game/KM18/Jogo/WBP_Painel.Lista_Atualiza` (`{CT}.Painel` {K})) {D(1)} {FOTO('r10_busca')} (`EditableTextBox.SetText` (`/Game/KM18/Jogo/WBP_Painel.Busca` (`{CT}.Painel` {K})) (`KismetTextLibrary.Conv_StringToText` "")) (`/Game/KM18/Jogo/WBP_Painel.Lista_Atualiza` (`{CT}.Painel` {K}))
    (`Actor.K2_SetActorLocation` (`{CT}.Rua` {K}) (`self.Inicio`) false true) {VIRA(-3, -6)}
    {H('18.35')} {D(7)} {FOTO('r06_entardecer')} {H('20.5')} {D(7)} {FOTO('r07_noite')}
    (`{CT}.Alterna` {K}) {D(8)} {FOTO('r08_noite_aerea')} {H('18.45')} {D(7)} {FOTO('r09_entardecer_aerea')} {X('quit')})
  (if (`KismetSystemLibrary.ParseParam` Linha "Volta")
    {D(1)} (set `self.Ct` (cast `{CT}` (`GameplayStatics.GetPlayerController` 0) :!pure true))
    (bind Rs (`GameplayStatics.GetAllActorsOfClassWithTag` "/Game/KM18/Jogo/BP_Rota.BP_Rota_C" "Calcada_Interna"))
    (set `self.Trilha` (cast `/Game/KM18/Jogo/BP_Rota` (`KismetArrayLibrary.Array_Get` Rs 0) :!pure true))
    (`Actor.K2_SetActorLocation` (`{CT}.Rua` {K}) (+ (`SplineComponent.GetLocationAtDistanceAlongSpline` (`/Game/KM18/Jogo/BP_Rota.Trajeto` (`self.Trilha`)) 0.0 "World") (`KismetMathLibrary.MakeVector` 0.0 0.0 110.0)) false true)
    {D(15)} {X('slomo 3')} (set `self.Volta` true) {D(255)} (set `self.Volta` false) {X('quit')})
  (if (`KismetSystemLibrary.ParseParam` Linha "Passeio")
    {D(1)} (set `self.Ct` (cast `{CT}` (`GameplayStatics.GetPlayerController` 0) :!pure true)) (`Widget.SetVisibility` (`{CT}.Painel` {K}) "Collapsed")
    {D(9)} {VIRA(-4, -6)} {D(1)} (set `self.Andando` true) {D(14)} (set `/Game/KM18/Jogo/BP_Pedestre.Correndo` (`{CT}.Rua` {K}) true) {D(5)} (set `self.Andando` false) {D(1)} (`{CT}.Alterna` {K}) {D(5)} {H('18.45')} {D(4)} {H('20.5')} {D(4)} (`{CT}.Alterna` {K}) {D(5)} {X('quit')}))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (`self.Volta`)                                                  
    (if (`KismetMathLibrary.RandomBoolWithWeight` 0.02)
      (bind Carros (`GameplayStatics.GetAllActorsOfClass` "/Game/KM18/Jogo/BP_VeiculoSimulado.BP_VeiculoSimulado_C"))
      (for Carro Carros (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Concat_StrStr` "CARRO " (`KismetStringLibrary.Concat_StrStr` (`KismetSystemLibrary.GetObjectName` Carro) (`KismetStringLibrary.Concat_StrStr` " " (`KismetStringLibrary.Conv_VectorToString` (`Actor.K2_GetActorLocation` Carro))))) false true)))
    (bind Tj (`/Game/KM18/Jogo/BP_Rota.Trajeto` (`self.Trilha`)))
    (bind Aqui (`Actor.K2_GetActorLocation` (`{CT}.Rua` {K})))
    (bind Dd (`SplineComponent.GetDistanceAlongSplineAtLocation` Tj Aqui "World"))
    (bind Alvo (`SplineComponent.GetLocationAtDistanceAlongSpline` Tj (`KismetMathLibrary.Percent_FloatFloat` (+ Dd 160.0) (`SplineComponent.GetSplineLength` Tj)) "World"))
    (bind Vai (- Alvo Aqui))
    (`Pawn.AddMovementInput` (`{CT}.Rua` {K}) (`KismetMathLibrary.Normal` (`KismetMathLibrary.MakeVector` (.x Vai) (.y Vai) 0.0)) 1.0 false)
    (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Concat_StrStr` "VOLTA_D " (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_DoubleToString` Dd) (`KismetStringLibrary.Concat_StrStr` " " (`KismetStringLibrary.Conv_VectorToString` Aqui)))) false true))
  (if (`self.Andando`) (`Pawn.AddMovementInput` (`{CT}.Rua` {K}) (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 -6.0)) 1.0 false) (`KismetSystemLibrary.PrintString` (`KismetStringLibrary.Concat_StrStr` "ROTEIRO_POS " (`KismetStringLibrary.Conv_VectorToString` (`Actor.K2_GetActorLocation` (`{CT}.Rua` {K})))) false true)))""", "EventGraph"); compila(b)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if not [a for a in AS.get_all_level_actors() if a.get_actor_label() == "Roteiro"]: a = AS.spawn_actor_from_class(cls("BP_Roteiro"), unreal.Vector()); a.set_actor_label("Roteiro"); a.set_folder_path("KM18/Jogo")
ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings(); ws.set_editor_property("default_game_mode", cls("BP_Modo"))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); print("ok", ws.get_editor_property("default_game_mode"))
