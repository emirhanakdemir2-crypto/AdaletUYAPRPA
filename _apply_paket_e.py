# -*- coding: utf-8 -*-
"""Paket E: PT katip kisi secimi - retry, genis selector, normalize, dinamik tik."""
from pathlib import Path

MAIN = Path(r"c:\Users\ab292500\Documents\UiPath\Sanal_Katip\Main.xaml")
text = MAIN.read_text(encoding="utf-8")

NEW_VARS = """                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTKatipRetrySayisi" />
                      <Variable x:TypeArguments="x:Int32" Default="3" Name="int_PTKatipMaxRetry" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_PTKatipRetryDevam" />
                      <Variable x:TypeArguments="x:String" Name="str_PTKatipSonucSelector" />"""

VAR_ANCHOR = '                      <Variable x:TypeArguments="x:String" Name="str_PTKatipArananNorm" />'
if "int_PTKatipRetrySayisi" not in text:
    text = text.replace(VAR_ANCHOR, VAR_ANCHOR + "\n" + NEW_VARS)

SCOPE = "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*' /&gt;"
SEL_BASE = (
    "&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='İş Aktarımı' role='internal frame' /&gt;"
    "&lt;java name='Hedef Kişi Yada Rolü Seçiniz' role='panel' /&gt;"
)
SEL_BROAD = SEL_BASE + "&lt;java role='tree' /&gt;&lt;java name='*(*)*' role='label' /&gt;"
SEL_KATIP = SEL_BASE + "&lt;java role='tree' /&gt;&lt;java name='Katip' role='label' /&gt;&lt;java name='*(*)*' role='label' /&gt;"
SEL_WND_BROAD = (
    "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;" + SEL_BROAD
)

NORM_UI = (
    "[If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), String.Empty, "
    "System.Text.RegularExpressions.Regex.Replace("
    "System.Text.RegularExpressions.Regex.Replace("
    "str_PTUiKatipLabel.Trim().ToLower(System.Globalization.CultureInfo.GetCultureInfo(\"tr-TR\"))"
    ".Replace(\"ı\",\"i\").Replace(\"ş\",\"s\").Replace(\"ğ\",\"g\").Replace(\"ü\",\"u\").Replace(\"ö\",\"o\").Replace(\"ç\",\"c\"), "
    "\"\\(\\d+\\)\", \"\"), \"\\s+\", \" \").Trim())]"
)

MATCH_EXPR = (
    "[Not String.IsNullOrWhiteSpace(str_PTUiKatipNorm) AndAlso "
    "Not String.IsNullOrWhiteSpace(str_PTKatipArananNorm) AndAlso "
    "str_PTKatipArananNorm.Split(New Char() {\" \"c}, StringSplitOptions.RemoveEmptyEntries).Length >= 2 AndAlso "
    "str_PTKatipArananNorm.Split(New Char() {\" \"c}, StringSplitOptions.RemoveEmptyEntries)"
    ".All(Function(t) str_PTUiKatipNorm.Contains(t))]"
)

SEL_BUILD = (
    "[string.Format(\"&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;"
    "&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='İş Aktarımı' role='internal frame' /&gt;"
    "&lt;java name='Hedef Kişi Yada Rolü Seçiniz' role='panel' /&gt;"
    "&lt;java role='tree' /&gt;&lt;java name='{0}' role='label' /&gt;\", "
    "str_PTUiKatipLabel.Trim().Replace(\"'\", \"''\"))]"
)

CLICK_SEL = (
    "[string.Format(\"&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='İş Aktarımı' role='internal frame' /&gt;"
    "&lt;java name='Hedef Kişi Yada Rolü Seçiniz' role='panel' /&gt;"
    "&lt;java role='tree' /&gt;&lt;java name='{0}' role='label' /&gt;\", "
    "str_PTUiKatipLabel.Trim().Replace(\"'\", \"''\"))]"
)

TOKEN_SEL = (
    "[string.Format(\"&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='İş Aktarımı' role='internal frame' /&gt;"
    "&lt;java name='Hedef Kişi Yada Rolü Seçiniz' role='panel' /&gt;"
    "&lt;java role='tree' /&gt;&lt;java name='*{0}*' role='label' /&gt;\", "
    "str_PTKatipArananNorm.Split(New Char() {\" \"c}, StringSplitOptions.RemoveEmptyEntries).FirstOrDefault())]"
)

NEW_BLOCK = f'''                                                  <Assign DisplayName="Assign bool_PTKatipSonucSecildi=False" sap2010:WorkflowViewState.IdRef="Assign_PTKatipSonucReset">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipSonucSecildi]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign bool_PTAktarHazir=False" sap2010:WorkflowViewState.IdRef="Assign_PTAktarHazirReset">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_PTAktarHazir]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign bool_PTKatipLabelEslesme=False" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelEslesmeReset">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipLabelEslesme]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign str_PTKatipArananNorm" sap2010:WorkflowViewState.IdRef="Assign_PTKatipArananNorm">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:String">[str_PTKatipArananNorm]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:String">[If(String.IsNullOrWhiteSpace(str_HedefKisi), String.Empty, str_HedefKisi.Trim().ToLower(System.Globalization.CultureInfo.GetCultureInfo("tr-TR")).Replace("ı","i").Replace("ş","s").Replace("ğ","g").Replace("ü","u").Replace("ö","o").Replace("ç","c"))]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign int_PTKatipRetrySayisi=0" sap2010:WorkflowViewState.IdRef="Assign_PTKatipRetryReset">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Int32">[int_PTKatipRetrySayisi]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Int32">0</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign bool_PTKatipRetryDevam=True" sap2010:WorkflowViewState.IdRef="Assign_PTKatipRetryDevamTrue">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipRetryDevam]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">True</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <While sap2010:WorkflowViewState.IdRef="While_PTKatipLabelRetry" Condition="[bool_PTKatipRetryDevam AndAlso int_PTKatipRetrySayisi &lt; int_PTKatipMaxRetry]">
                                                    <While.Body>
                                                      <Sequence DisplayName="PT katip label retry govdesi" sap2010:WorkflowViewState.IdRef="Sequence_PTKatipLabelRetryBody">
                                                        <Assign DisplayName="Assign int_PTKatipRetrySayisi++" sap2010:WorkflowViewState.IdRef="Assign_PTKatipRetryInc">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Int32">[int_PTKatipRetrySayisi]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Int32">[int_PTKatipRetrySayisi + 1]</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <Assign DisplayName="Assign str_PTUiKatipLabel bos (retry basi)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelBosRetry">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:String">[str_PTUiKatipLabel]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <Assign DisplayName="Assign bool_PTKatipLabelEslesme=False (retry basi)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelEslesmeRetryReset">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipLabelEslesme]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <TryCatch DisplayName="PT katip label oku (tree sicil)" sap2010:WorkflowViewState.IdRef="TryCatch_PTKatipLabelOkuBroad">
                                                          <TryCatch.Try>
                                                            <uix:NGetText DisplayName="Get Text katip satiri (tree sicil)" HealingAgentBehavior="Disabled" sap2010:WorkflowViewState.IdRef="NGetText_PTKatipLabelBroad" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_PTUiKatipLabel]" Version="V5">
                                                              <uix:NGetText.Target>
                                                                <uix:TargetAnchorable DesignTimeRectangle="790, 454, 136, 14" ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_BROAD}" Guid="bc369168-a7b2-46ac-83f4-7bd231371d42" InformativeScreenshot="295914df167435f0013c482cca192c30.jpg" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                              </uix:NGetText.Target>
                                                            </uix:NGetText>
                                                          </TryCatch.Try>
                                                          <TryCatch.Catches>
                                                            <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_PTKatipLabelOkuBroad">
                                                              <ActivityAction x:TypeArguments="s:Exception">
                                                                <ActivityAction.Argument>
                                                                  <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                                </ActivityAction.Argument>
                                                                <Assign DisplayName="Assign str_PTUiKatipLabel bos (broad hata)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelBosBroad">
                                                                  <Assign.To>
                                                                    <OutArgument x:TypeArguments="x:String">[str_PTUiKatipLabel]</OutArgument>
                                                                  </Assign.To>
                                                                  <Assign.Value>
                                                                    <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                                  </Assign.Value>
                                                                </Assign>
                                                              </ActivityAction>
                                                            </Catch>
                                                          </TryCatch.Catches>
                                                        </TryCatch>
                                                        <If Condition="[String.IsNullOrWhiteSpace(str_PTUiKatipLabel)]" sap2010:WorkflowViewState.IdRef="If_PTKatipLabelBroadBos">
                                                          <If.Then>
                                                            <TryCatch DisplayName="PT katip label oku (Katip alti sicil)" sap2010:WorkflowViewState.IdRef="TryCatch_PTKatipLabelOkuKatip">
                                                              <TryCatch.Try>
                                                                <uix:NGetText DisplayName="Get Text katip satiri (Katip alti)" HealingAgentBehavior="Disabled" sap2010:WorkflowViewState.IdRef="NGetText_PTKatipLabelKatip" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_PTUiKatipLabel]" Version="V5">
                                                                  <uix:NGetText.Target>
                                                                    <uix:TargetAnchorable DesignTimeRectangle="790, 454, 136, 14" ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_KATIP}" Guid="d1e2f3a4-b5c6-7890-abcd-ef123456e101" InformativeScreenshot="295914df167435f0013c482cca192c30.jpg" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                                  </uix:NGetText.Target>
                                                                </uix:NGetText>
                                                              </TryCatch.Try>
                                                              <TryCatch.Catches>
                                                                <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_PTKatipLabelOkuKatip">
                                                                  <ActivityAction x:TypeArguments="s:Exception">
                                                                    <ActivityAction.Argument>
                                                                      <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                                    </ActivityAction.Argument>
                                                                    <Assign DisplayName="Assign str_PTUiKatipLabel bos (katip hata)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelBosKatip">
                                                                      <Assign.To>
                                                                        <OutArgument x:TypeArguments="x:String">[str_PTUiKatipLabel]</OutArgument>
                                                                      </Assign.To>
                                                                      <Assign.Value>
                                                                        <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                                      </Assign.Value>
                                                                    </Assign>
                                                                  </ActivityAction>
                                                                </Catch>
                                                              </TryCatch.Catches>
                                                            </TryCatch>
                                                          </If.Then>
                                                        </If>
                                                        <If Condition="[String.IsNullOrWhiteSpace(str_PTUiKatipLabel) AndAlso Not String.IsNullOrWhiteSpace(str_PTKatipArananNorm)]" sap2010:WorkflowViewState.IdRef="If_PTKatipLabelKatipBos">
                                                          <If.Then>
                                                            <TryCatch DisplayName="PT katip label oku (ad token wildcard)" sap2010:WorkflowViewState.IdRef="TryCatch_PTKatipLabelOkuToken">
                                                              <TryCatch.Try>
                                                                <uix:NGetText DisplayName="Get Text katip satiri (ad token)" HealingAgentBehavior="Disabled" sap2010:WorkflowViewState.IdRef="NGetText_PTKatipLabelToken" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_PTUiKatipLabel]" Version="V5">
                                                                  <uix:NGetText.Target>
                                                                    <uix:TargetAnchorable DesignTimeRectangle="790, 454, 136, 14" ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="{TOKEN_SEL}" Guid="e2f3a4b5-c6d7-8901-bcde-f12345678902" InformativeScreenshot="295914df167435f0013c482cca192c30.jpg" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                                  </uix:NGetText.Target>
                                                                </uix:NGetText>
                                                              </TryCatch.Try>
                                                              <TryCatch.Catches>
                                                                <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_PTKatipLabelOkuToken">
                                                                  <ActivityAction x:TypeArguments="s:Exception">
                                                                    <ActivityAction.Argument>
                                                                      <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                                    </ActivityAction.Argument>
                                                                    <Assign DisplayName="Assign str_PTUiKatipLabel bos (token hata)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelBosToken">
                                                                      <Assign.To>
                                                                        <OutArgument x:TypeArguments="x:String">[str_PTUiKatipLabel]</OutArgument>
                                                                      </Assign.To>
                                                                      <Assign.Value>
                                                                        <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                                      </Assign.Value>
                                                                    </Assign>
                                                                  </ActivityAction>
                                                                </Catch>
                                                              </TryCatch.Catches>
                                                            </TryCatch>
                                                          </If.Then>
                                                        </If>
                                                        <Assign DisplayName="Assign str_PTUiKatipNorm" sap2010:WorkflowViewState.IdRef="Assign_PTUiKatipNorm">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:String">[str_PTUiKatipNorm]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:String">{NORM_UI}</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <Assign DisplayName="Assign bool_PTKatipLabelEslesme" sap2010:WorkflowViewState.IdRef="Assign_PTKatipLabelEslesme">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipLabelEslesme]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">{MATCH_EXPR}</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <ui:LogMessage DisplayName="Log - PT katip label retry teshis" sap2010:WorkflowViewState.IdRef="LogMessage_PTKatipLabelRetryTeshis" Level="Info" Message="[&quot;PT katip label retry. deneme=&quot; + int_PTKatipRetrySayisi.ToString + &quot;/&quot; + int_PTKatipMaxRetry.ToString + &quot; aranan=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot; arananNorm=&quot; + If(String.IsNullOrEmpty(str_PTKatipArananNorm), &quot;(bos)&quot;, str_PTKatipArananNorm) + &quot; uiLabel=&quot; + If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), &quot;(bos/okunamadi)&quot;, str_PTUiKatipLabel) + &quot; uiNorm=&quot; + If(String.IsNullOrEmpty(str_PTUiKatipNorm), &quot;(bos)&quot;, str_PTUiKatipNorm) + &quot; eslesme=&quot; + bool_PTKatipLabelEslesme.ToString]" />
                                                        <If Condition="[bool_PTKatipLabelEslesme]" sap2010:WorkflowViewState.IdRef="If_PTKatipLabelRetryEslesti">
                                                          <If.Then>
                                                            <Sequence DisplayName="PT katip label eslesti (retry)" sap2010:WorkflowViewState.IdRef="Sequence_PTKatipLabelRetryEslesti">
                                                              <Assign DisplayName="Assign str_PTKatipSonucSelector" sap2010:WorkflowViewState.IdRef="Assign_PTKatipSonucSelector">
                                                                <Assign.To>
                                                                  <OutArgument x:TypeArguments="x:String">[str_PTKatipSonucSelector]</OutArgument>
                                                                </Assign.To>
                                                                <Assign.Value>
                                                                  <InArgument x:TypeArguments="x:String">{SEL_BUILD}</InArgument>
                                                                </Assign.Value>
                                                              </Assign>
                                                              <Assign DisplayName="Assign bool_PTKatipRetryDevam=False (eslesti)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipRetryDurEslesti">
                                                                <Assign.To>
                                                                  <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipRetryDevam]</OutArgument>
                                                                </Assign.To>
                                                                <Assign.Value>
                                                                  <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                                </Assign.Value>
                                                              </Assign>
                                                            </Sequence>
                                                          </If.Then>
                                                          <If.Else>
                                                            <Delay Duration="00:00:01" sap2010:WorkflowViewState.IdRef="Delay_PTKatipLabelRetry" />
                                                          </If.Else>
                                                        </If>
                                                      </Sequence>
                                                    </While.Body>
                                                  </While>
                                                  <ui:LogMessage DisplayName="Log - PT katip label eslesme teshis" sap2010:WorkflowViewState.IdRef="LogMessage_PTKatipLabelTeshis" Level="Info" Message="[&quot;PT katip label teshis (final). deneme=&quot; + int_PTKatipRetrySayisi.ToString + &quot;/&quot; + int_PTKatipMaxRetry.ToString + &quot; aranan=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot; arananNorm=&quot; + If(String.IsNullOrEmpty(str_PTKatipArananNorm), &quot;(bos)&quot;, str_PTKatipArananNorm) + &quot; uiLabel=&quot; + If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), &quot;(bos/okunamadi)&quot;, str_PTUiKatipLabel) + &quot; uiNorm=&quot; + If(String.IsNullOrEmpty(str_PTUiKatipNorm), &quot;(bos)&quot;, str_PTUiKatipNorm) + &quot; eslesme=&quot; + bool_PTKatipLabelEslesme.ToString + &quot; selector=&quot; + If(String.IsNullOrEmpty(str_PTKatipSonucSelector), &quot;(yok)&quot;, &quot;(dinamik)&quot;)]" />
                                                  <If Condition="[bool_PTKatipLabelEslesme]" sap2010:WorkflowViewState.IdRef="If_PTKatipLabelEslesme">
                                                    <If.Then>
                                                      <Sequence DisplayName="PT katip label eslesti - sonuc sec" sap2010:WorkflowViewState.IdRef="Sequence_PTKatipLabelEslesmeThen">
                                                        <ui:UiElementExists DisplayName="Element Exists - PT katip kisi satiri" Exists="[bool_PTKatipSonucMevcut]" sap2010:WorkflowViewState.IdRef="UiElementExists_PTKatipSonuc">
                                                          <ui:UiElementExists.Target>
                                                            <ui:Target ClippingRegion="{{x:Null}}" Element="{{x:Null}}" Id="c54b1ad0-10bc-47c0-8f00-f6bafa1aa708" Selector="[str_PTKatipSonucSelector]" TimeoutMS="3000">
                                                              <ui:Target.WaitForReady>
                                                                <InArgument x:TypeArguments="ui:WaitForReady" />
                                                              </ui:Target.WaitForReady>
                                                            </ui:Target>
                                                          </ui:UiElementExists.Target>
                                                        </ui:UiElementExists>
                                                        <If Condition="[bool_PTKatipSonucMevcut]" sap2010:WorkflowViewState.IdRef="If_PTKatipSonucMevcut">
                                                          <If.Then>
                                                            <TryCatch DisplayName="Para/tahsilat katip sonuc secimi (guvenli)" sap2010:WorkflowViewState.IdRef="TryCatch_PTKatipSonuc">
                                                              <TryCatch.Try>
                                                                <Sequence DisplayName="Katip sonuc cift tik" sap2010:WorkflowViewState.IdRef="Sequence_PTKatipSonucTry">
                                                                  <uix:NClick ActivateBefore="True" ClickType="[UiPath.UIAutomationNext.Enums.NClickType.Double]" DisplayName="Katip sonuc satiri - cift tik (para/tahsilat fare)" HealingAgentBehavior="Disabled" sap:VirtualizedContainerService.HintSize="418,194" sap2010:WorkflowViewState.IdRef="NClick_PTKatipSonuc" InteractionMode="SameAsCard" KeyModifiers="None" MouseButton="Left" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Version="V5">
                                                                    <uix:NClick.Target>
                                                                      <uix:TargetAnchorable DesignTimeRectangle="790, 454, 136, 14" ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="{CLICK_SEL}" Guid="bc369168-a7b2-46ac-83f4-7bd231371d42" InformativeScreenshot="295914df167435f0013c482cca192c30.jpg" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                                    </uix:NClick.Target>
                                                                  </uix:NClick>
                                                                  <Assign DisplayName="Assign bool_PTKatipSonucSecildi=True" sap2010:WorkflowViewState.IdRef="Assign_PTKatipSonucOk">
                                                                    <Assign.To>
                                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipSonucSecildi]</OutArgument>
                                                                    </Assign.To>
                                                                    <Assign.Value>
                                                                      <InArgument x:TypeArguments="x:Boolean">[True]</InArgument>
                                                                    </Assign.Value>
                                                                  </Assign>
                                                                </Sequence>
                                                              </TryCatch.Try>
                                                              <TryCatch.Catches>
                                                                <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_PTKatipSonuc">
                                                                  <ActivityAction x:TypeArguments="s:Exception">
                                                                    <ActivityAction.Argument>
                                                                      <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                                    </ActivityAction.Argument>
                                                                    <Sequence DisplayName="Katip sonuc secim hatasi" sap2010:WorkflowViewState.IdRef="Sequence_PTKatipSonucCatch">
                                                                      <Assign DisplayName="Assign bool_PTKatipSonucSecildi=False (hata)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipSonucFail">
                                                                        <Assign.To>
                                                                          <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipSonucSecildi]</OutArgument>
                                                                        </Assign.To>
                                                                        <Assign.Value>
                                                                          <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                                        </Assign.Value>
                                                                      </Assign>
                                                                      <ui:LogMessage DisplayName="Log - PT katip sonuc tik hatasi" sap2010:WorkflowViewState.IdRef="LogMessage_PTKatipSonucTikHata" Level="Warn" Message="[&quot;Para/tahsilat: hedef katip sonuc satiri tiklanamadi, aktarim atlanacak. str_HedefKisi=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot; uiLabel=&quot; + If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), &quot;(bos)&quot;, str_PTUiKatipLabel) + &quot; Hata=&quot; + exception.Message]" />
                                                                    </Sequence>
                                                                  </ActivityAction>
                                                                </Catch>
                                                              </TryCatch.Catches>
                                                            </TryCatch>
                                                          </If.Then>
                                                          <If.Else>
                                                            <ui:LogMessage DisplayName="Log - PT katip sonuc bulunamadi" sap2010:WorkflowViewState.IdRef="LogMessage_PTKatipSonucBulunamadi" Level="Warn" Message="[&quot;Para/tahsilat: katip kisi satiri gorunur degil, aktarim atlanacak. str_HedefKisi=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot; uiLabel=&quot; + If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), &quot;(bos)&quot;, str_PTUiKatipLabel) + &quot; selector=&quot; + If(String.IsNullOrEmpty(str_PTKatipSonucSelector), &quot;(yok)&quot;, str_PTKatipSonucSelector)]" />
                                                          </If.Else>
                                                        </If>
                                                      </Sequence>
                                                    </If.Then>
                                                    <If.Else>
                                                      <ui:LogMessage DisplayName="Log - PT katip label eslesmedi" sap2010:WorkflowViewState.IdRef="LogMessage_PTKatipLabelEslesmedi" Level="Warn" Message="[&quot;Para/tahsilat: katip sonuc label hedef kisi ile eslesmedi, tik atlanacak. str_HedefKisi=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot; uiLabel=&quot; + If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), &quot;(bos/okunamadi)&quot;, str_PTUiKatipLabel) + &quot; uiNorm=&quot; + If(String.IsNullOrEmpty(str_PTUiKatipNorm), &quot;(bos)&quot;, str_PTUiKatipNorm) + &quot; deneme=&quot; + int_PTKatipRetrySayisi.ToString + &quot;/&quot; + int_PTKatipMaxRetry.ToString]" />
                                                    </If.Else>
                                                  </If>'''

START = '                                                  <Delay Duration="00:00:02" sap:VirtualizedContainerService.HintSize="418,123" sap2010:WorkflowViewState.IdRef="Delay_8" />'
END = '                                                  <If Condition="[bool_PTKatipSonucSecildi]" sap2010:WorkflowViewState.IdRef="If_PTKatipSonucSecildi">'

start_idx = text.find(START)
end_idx = text.find(END)
if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
    raise SystemExit(f"Markers not found: start={start_idx}, end={end_idx}")

text = text[:start_idx] + NEW_BLOCK + "\n" + text[end_idx:]

MAIN.write_text(text, encoding="utf-8")
print("Paket E applied.")

import re
import xml.etree.ElementTree as ET

ET.parse(MAIN)
ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', MAIN.read_text(encoding="utf-8"))
from collections import Counter
dups = [k for k, v in Counter(ids).items() if v > 1]
print("XML well-formed: OK")
print("Duplicate IdRef:", "OK" if not dups else dups)
