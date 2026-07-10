# -*- coding: utf-8 -*-
"""Paket D: Direct Hukuk Arama senkronizasyon (Faz D.1 + D.2)."""
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

MAIN = Path(__file__).resolve().parent / "Main.xaml"

SCOPE = "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*' /&gt;"
SEL_FRAME = (
    "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;"
    "&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;"
)
SEL_YIL = (
    "&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;"
    "&lt;java cls='FormattedTextField' role='text' /&gt;"
)
SEL_SIRA = (
    "&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;"
    "&lt;java cls='FormattedTextField' idx='2' role='text' /&gt;"
)
SEL_TABLE_ESAS = (
    "&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;"
    "&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;"
    "&lt;java cls='UyapJTable' role='table' /&gt;"
    "&lt;java role='label' tableCol='0' tableRow='0' /&gt;"
)

NEW_VARS = """                      <Variable x:TypeArguments="x:Boolean" Name="bool_HukukAramaAcikDirect" />
                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_DirectEsasRetrySayisi" />
                      <Variable x:TypeArguments="x:Int32" Default="3" Name="int_DirectEsasMaxRetry" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_DirectEsasRetryDevam" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_DirectStaleSonuc" />
                      <Variable x:TypeArguments="x:String" Name="str_HukukUiYilDirect" />
                      <Variable x:TypeArguments="x:String" Name="str_HukukUiSiraDirect" />"""

DIRECT_BLOCK = f'''                                <Delay Duration="00:00:01" sap2010:WorkflowViewState.IdRef="Delay_HukukAramaAcilisDirect" />
                                <ui:UiElementExists DisplayName="Element Exists - Dosya Arama Ekrani (Direct)" Exists="[bool_HukukAramaAcikDirect]" sap2010:WorkflowViewState.IdRef="UiElementExists_HukukAramaAcikDirect">
                                  <ui:UiElementExists.Target>
                                    <ui:Target Selector="{SEL_FRAME}" TimeoutMS="5000" />
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <If Condition="[bool_HukukAramaAcikDirect]" sap2010:WorkflowViewState.IdRef="If_HukukAramaAcikDirect">
                                  <If.Then>
                                    <Sequence DisplayName="Hukuk arama acik (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_HukukAramaAcikDirect">
                                      <If Condition="[bool_DosyaNoGecerli AndAlso Not String.IsNullOrWhiteSpace(str_DosyaYil) AndAlso Not String.IsNullOrWhiteSpace(str_DosyaSira)]" sap2010:WorkflowViewState.IdRef="If_DosyaNoGecerliDirect">
                                        <If.Then>
                                          <Sequence DisplayName="Hukuk arama Type Into (doğrudan)" sap2010:WorkflowViewState.IdRef="Sequence_HukukTypeIntoDirect">
                                            <uix:NTypeInto ActivateBefore="True" ClickBeforeMode="Single" ClipboardMode="Never" DisplayName="Type Into yil (Direct)" EmptyFieldMode="SingleLine" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NTypeInto_7" InteractionMode="SameAsCard" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Text="[str_DosyaYil]" Version="V5">
                                              <uix:NTypeInto.Target>
                                                <uix:TargetAnchorable DesignTimeRectangle="637, 210, 69, 24" ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_YIL}" Guid="40edf53c-ed36-438d-9f3b-6c23eb9f80f6" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                              </uix:NTypeInto.Target>
                                            </uix:NTypeInto>
                                            <uix:NTypeInto ActivateBefore="True" ClickBeforeMode="Single" ClipboardMode="Never" DisplayName="Type Into sira (Direct)" EmptyFieldMode="SingleLine" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NTypeInto_9" InteractionMode="SameAsCard" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Text="[string.Format(&quot;{{0}}[k(enter)]&quot;, str_DosyaSira)]" Version="V5">
                                              <uix:NTypeInto.Target>
                                                <uix:TargetAnchorable DesignTimeRectangle="722, 210, 80, 24" ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_SIRA}" Guid="379ce2c9-1163-4662-b766-9defac7c27c4" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                              </uix:NTypeInto.Target>
                                            </uix:NTypeInto>
                                            <TryCatch DisplayName="Yil/sira alan okuma (Direct)" sap2010:WorkflowViewState.IdRef="TryCatch_HukukAlanOkuDirect">
                                              <TryCatch.Try>
                                                <Sequence DisplayName="Alan icerik log (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_HukukAlanOkuDirect">
                                                  <uix:NGetText DisplayName="Get Text yil alani (Direct)" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NGetText_HukukUiYilDirect" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_HukukUiYilDirect]" Version="V5">
                                                    <uix:NGetText.Target>
                                                      <uix:TargetAnchorable ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_YIL}" Guid="40edf53c-ed36-438d-9f3b-6c23eb9f80f7" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                    </uix:NGetText.Target>
                                                  </uix:NGetText>
                                                  <uix:NGetText DisplayName="Get Text sira alani (Direct)" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NGetText_HukukUiSiraDirect" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_HukukUiSiraDirect]" Version="V5">
                                                    <uix:NGetText.Target>
                                                      <uix:TargetAnchorable ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_SIRA}" Guid="379ce2c9-1163-4662-b766-9defac7c27c5" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                    </uix:NGetText.Target>
                                                  </uix:NGetText>
                                                  <ui:LogMessage DisplayName="Log - Hukuk arama alan icerigi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukAlanIcerikDirect" Level="Info" Message="[&quot;Hukuk arama alan icerigi (Direct). yazilan_yil=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaYil), &quot;(bos)&quot;, str_DosyaYil) + &quot; yazilan_sira=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaSira), &quot;(bos)&quot;, str_DosyaSira) + &quot; ui_yil=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiYilDirect), &quot;(bos)&quot;, str_HukukUiYilDirect) + &quot; ui_sira=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiSiraDirect), &quot;(bos)&quot;, str_HukukUiSiraDirect)]" />
                                                </Sequence>
                                              </TryCatch.Try>
                                              <TryCatch.Catches>
                                                <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_HukukAlanOkuDirect">
                                                  <ActivityAction x:TypeArguments="s:Exception">
                                                    <ActivityAction.Argument>
                                                      <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                    </ActivityAction.Argument>
                                                    <ui:LogMessage DisplayName="Log - Hukuk arama alan okuma hatasi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukAlanOkuHataDirect" Level="Warn" Message="[&quot;Hukuk arama alan okuma hatasi (Direct): &quot; + exception.Message]" />
                                                  </ActivityAction>
                                                </Catch>
                                              </TryCatch.Catches>
                                            </TryCatch>
                                          </Sequence>
                                        </If.Then>
                                        <If.Else>
                                          <ui:LogMessage DisplayName="Log - Hukuk arama atlandı (doğrudan)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukAtlandiDirect" Level="Info" Message="[&quot;Geçersiz dosya no nedeniyle hukuk arama atlandı: &quot; + str_DosyaNo]" />
                                        </If.Else>
                                      </If>
                                      <Assign DisplayName="Assign bool_EsasNoGuvenli=False (Direct)" sap2010:WorkflowViewState.IdRef="Assign_EsasNoGuvenliResetDirect">
                                        <Assign.To>
                                          <OutArgument x:TypeArguments="x:Boolean">[bool_EsasNoGuvenli]</OutArgument>
                                        </Assign.To>
                                        <Assign.Value>
                                          <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                        </Assign.Value>
                                      </Assign>
                                      <If Condition="[bool_DosyaNoGecerli AndAlso Not String.IsNullOrWhiteSpace(str_DosyaYil) AndAlso Not String.IsNullOrWhiteSpace(str_DosyaSira)]" sap2010:WorkflowViewState.IdRef="If_EsasNoDogrulamaDirect">
                                        <If.Then>
                                          <Sequence DisplayName="Esas no dogrulama (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_EsasNoDogrulamaDirect">
                                            <Assign DisplayName="Assign str_BeklenenEsasNo (Direct)" sap2010:WorkflowViewState.IdRef="Assign_BeklenenEsasNoDirect">
                                              <Assign.To>
                                                <OutArgument x:TypeArguments="x:String">[str_BeklenenEsasNo]</OutArgument>
                                              </Assign.To>
                                              <Assign.Value>
                                                <InArgument x:TypeArguments="x:String">[If(System.Text.RegularExpressions.Regex.IsMatch(If(String.IsNullOrWhiteSpace(str_DosyaNo), String.Empty, str_DosyaNo.Trim()), "^\\d{{4}}/\\d+$"), System.Text.RegularExpressions.Regex.Match(str_DosyaNo.Trim(), "\\d{{4}}/\\d+").Value, str_DosyaYil.Trim() + "/" + str_DosyaSira.Trim())]</InArgument>
                                              </Assign.Value>
                                            </Assign>
                                            <Assign DisplayName="Assign int_DirectEsasRetrySayisi=0 (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectEsasRetryReset">
                                              <Assign.To>
                                                <OutArgument x:TypeArguments="x:Int32">[int_DirectEsasRetrySayisi]</OutArgument>
                                              </Assign.To>
                                              <Assign.Value>
                                                <InArgument x:TypeArguments="x:Int32">0</InArgument>
                                              </Assign.Value>
                                            </Assign>
                                            <Assign DisplayName="Assign bool_DirectEsasRetryDevam=True (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectEsasRetryDevamTrue">
                                              <Assign.To>
                                                <OutArgument x:TypeArguments="x:Boolean">[bool_DirectEsasRetryDevam]</OutArgument>
                                              </Assign.To>
                                              <Assign.Value>
                                                <InArgument x:TypeArguments="x:Boolean">True</InArgument>
                                              </Assign.Value>
                                            </Assign>
                                            <While sap2010:WorkflowViewState.IdRef="While_DirectEsasRetry" Condition="[bool_DirectEsasRetryDevam AndAlso int_DirectEsasRetrySayisi &lt; int_DirectEsasMaxRetry]">
                                              <While.Body>
                                                <Sequence DisplayName="Direct esas retry govdesi" sap2010:WorkflowViewState.IdRef="Sequence_DirectEsasRetryBody">
                                                  <Assign DisplayName="Assign int_DirectEsasRetrySayisi++ (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectEsasRetryInc">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Int32">[int_DirectEsasRetrySayisi]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Int32">[int_DirectEsasRetrySayisi + 1]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign str_HukukUiEsasNo bos (retry basi) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_HukukUiEsasNoBosRetryDirect">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:String">[str_HukukUiEsasNo]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <Assign DisplayName="Assign bool_DirectStaleSonuc=False (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectStaleReset">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_DirectStaleSonuc]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <TryCatch DisplayName="Esas no NGetText retry (Direct)" sap2010:WorkflowViewState.IdRef="TryCatch_HukukEsasOkuDirect">
                                                    <TryCatch.Try>
                                                      <uix:NGetText DisplayName="Get Text esas no (Hukuk arama sonucu) (Direct)" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NGetText_HukukUiEsasNoDirect" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_HukukUiEsasNo]" Version="V5">
                                                        <uix:NGetText.Target>
                                                          <uix:TargetAnchorable ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_TABLE_ESAS}" Guid="f1a2b3c4-d5e6-7890-abcd-ef123456f101" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                        </uix:NGetText.Target>
                                                      </uix:NGetText>
                                                    </TryCatch.Try>
                                                    <TryCatch.Catches>
                                                      <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_HukukEsasOkuDirect">
                                                        <ActivityAction x:TypeArguments="s:Exception">
                                                          <ActivityAction.Argument>
                                                            <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                          </ActivityAction.Argument>
                                                          <Assign DisplayName="Assign str_HukukUiEsasNo bos (hata) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_HukukUiEsasNoBosDirect">
                                                            <Assign.To>
                                                              <OutArgument x:TypeArguments="x:String">[str_HukukUiEsasNo]</OutArgument>
                                                            </Assign.To>
                                                            <Assign.Value>
                                                              <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                            </Assign.Value>
                                                          </Assign>
                                                        </ActivityAction>
                                                      </Catch>
                                                    </TryCatch.Catches>
                                                  </TryCatch>
                                                  <Assign DisplayName="Assign bool_EsasNoGuvenli (karsilastir) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_EsasNoGuvenliKarsilastirDirect">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_EsasNoGuvenli]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">[Not String.IsNullOrEmpty(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), String.Empty, str_BeklenenEsasNo.Trim().Replace(" ", String.Empty)), "\\d{{4}}/\\d+").Value) AndAlso System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), String.Empty, str_BeklenenEsasNo.Trim().Replace(" ", String.Empty)), "\\d{{4}}/\\d+").Value.Equals(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), String.Empty, str_HukukUiEsasNo.Trim().Replace(" ", String.Empty)), "\\d{{4}}/\\d+").Value, StringComparison.Ordinal)]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                  <If Condition="[bool_EsasNoGuvenli]" sap2010:WorkflowViewState.IdRef="If_DirectEsasEslestiRetry">
                                                    <If.Then>
                                                      <Sequence DisplayName="Direct esas eslesti (retry)" sap2010:WorkflowViewState.IdRef="Sequence_DirectEsasEslestiRetry">
                                                        <Assign DisplayName="Assign bool_DirectEsasRetryDevam=False (eslesti) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectEsasRetryDurEslesti">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_DirectEsasRetryDevam]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <ui:LogMessage DisplayName="Log - Esas no dogrulandi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_EsasNoOkDirect" Level="Info" Message="[&quot;Hukuk arama sonrasi esas no dogrulandi (Direct). deneme=&quot; + int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString + &quot; stale=False arama_tekrar=False beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo) + &quot; bool_EsasNoGuvenli=True&quot;]" />
                                                      </Sequence>
                                                    </If.Then>
                                                    <If.Else>
                                                      <Sequence DisplayName="Direct esas eslesmedi (retry)" sap2010:WorkflowViewState.IdRef="Sequence_DirectEsasEslesmediRetry">
                                                        <Assign DisplayName="Assign bool_DirectStaleSonuc (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectStaleFlag">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_DirectStaleSonuc]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">[Not String.IsNullOrEmpty(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), String.Empty, str_HukukUiEsasNo.Trim().Replace(" ", String.Empty)), "\\d{{4}}/\\d+").Value) AndAlso Not System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), String.Empty, str_BeklenenEsasNo.Trim().Replace(" ", String.Empty)), "\\d{{4}}/\\d+").Value.Equals(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), String.Empty, str_HukukUiEsasNo.Trim().Replace(" ", String.Empty)), "\\d{{4}}/\\d+").Value, StringComparison.Ordinal)]</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <If Condition="[int_DirectEsasRetrySayisi &lt; int_DirectEsasMaxRetry]" sap2010:WorkflowViewState.IdRef="If_DirectEsasRetryDevam">
                                                          <If.Then>
                                                            <Sequence DisplayName="Direct esas stale - tekrar dene" sap2010:WorkflowViewState.IdRef="Sequence_DirectEsasStaleRetry">
                                                              <ui:LogMessage DisplayName="Log - Direct esas stale/retry" sap2010:WorkflowViewState.IdRef="LogMessage_DirectEsasStaleRetry" Level="Warn" Message="[&quot;Hukuk arama sonucu beklenen esas ile eslesmedi (Direct); stale/retry. deneme=&quot; + int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString + &quot; stale=&quot; + bool_DirectStaleSonuc.ToString + &quot; tur=&quot; + If(bool_DirectStaleSonuc, &quot;stale&quot;, &quot;gercek_uyusmazlik_adayi&quot;) + &quot; beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo) + &quot; arama_tekrar=True bool_EsasNoGuvenli=False&quot;]" />
                                                              <Delay Duration="00:00:01" sap2010:WorkflowViewState.IdRef="Delay_DirectEsasStaleBekle" />
                                                              <uix:NTypeInto ActivateBefore="True" ClickBeforeMode="Single" ClipboardMode="Never" DisplayName="Type Into sira retry (Direct)" EmptyFieldMode="SingleLine" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NTypeInto_9Retry" InteractionMode="SameAsCard" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Text="[string.Format(&quot;{{0}}[k(enter)]&quot;, str_DosyaSira)]" Version="V5">
                                                                <uix:NTypeInto.Target>
                                                                  <uix:TargetAnchorable ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="{SEL_SIRA}" Guid="379ce2c9-1163-4662-b766-9defac7c27c6" ScopeSelectorArgument="{SCOPE}" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                                </uix:NTypeInto.Target>
                                                              </uix:NTypeInto>
                                                            </Sequence>
                                                          </If.Then>
                                                          <If.Else>
                                                            <Sequence DisplayName="Direct esas retry bitti" sap2010:WorkflowViewState.IdRef="Sequence_DirectEsasRetryBitti">
                                                              <Assign DisplayName="Assign bool_DirectEsasRetryDevam=False (Direct)" sap2010:WorkflowViewState.IdRef="Assign_DirectEsasRetryDurBitti">
                                                                <Assign.To>
                                                                  <OutArgument x:TypeArguments="x:Boolean">[bool_DirectEsasRetryDevam]</OutArgument>
                                                                </Assign.To>
                                                                <Assign.Value>
                                                                  <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                                </Assign.Value>
                                                              </Assign>
                                                              <ui:LogMessage DisplayName="Log - Direct esas retry bitti" sap2010:WorkflowViewState.IdRef="LogMessage_DirectEsasRetryBitti" Level="Warn" Message="[&quot;Hukuk arama sonrasi beklenen esas gorunmedi (Direct); max retry asildi. deneme=&quot; + int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString + &quot; stale=&quot; + bool_DirectStaleSonuc.ToString + &quot; tur=&quot; + If(bool_DirectStaleSonuc, &quot;stale&quot;, &quot;gercek_uyusmazlik&quot;) + &quot; beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo) + &quot; arama_tekrar=False bool_EsasNoGuvenli=False&quot;]" />
                                                            </Sequence>
                                                          </If.Else>
                                                        </If>
                                                      </Sequence>
                                                    </If.Else>
                                                  </If>
                                                </Sequence>
                                              </While.Body>
                                            </While>
                                            <If Condition="[bool_EsasNoGuvenli]" sap2010:WorkflowViewState.IdRef="If_EsasNoEslestiDirect">
                                              <If.Then>
                                                <ui:LogMessage DisplayName="Log - Direct esas dogrulama tamam" sap2010:WorkflowViewState.IdRef="LogMessage_DirectEsasDogrulamaTamam" Level="Info" Message="[&quot;Direct esas dogrulama tamam. bool_EsasNoGuvenli=True beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo)]" />
                                              </If.Then>
                                              <If.Else>
                                                <If Condition="[Not String.IsNullOrEmpty(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), String.Empty, str_HukukUiEsasNo.Trim().Replace(&quot; &quot;, String.Empty)), &quot;\\d{{4}}/\\d+&quot;).Value)]" sap2010:WorkflowViewState.IdRef="If_DirectSonucVarAmaYanlis">
                                                  <If.Then>
                                                    <Sequence DisplayName="Esas no uyusmazligi (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_EsasNoUyusmazDirect">
                                                      <ui:LogMessage DisplayName="Log - Esas no uyusmazligi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_EsasNoUyusmazDirect" Level="Warn" Message="[&quot;Hukuk arama sonrasi esas no uyusmazligi (Direct); satir guvenli atlanacak. deneme=&quot; + int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString + &quot; stale=&quot; + bool_DirectStaleSonuc.ToString + &quot; tur=gercek_uyusmazlik beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo) + &quot; str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo) + &quot; bool_EsasNoGuvenli=False&quot;]" />
                                                      <Assign DisplayName="Assign bool_SatirIslenebilir=False (esas no) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_SatirIslenebilirEsasNoDirect">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:Boolean">[bool_SatirIslenebilir]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <TryCatch DisplayName="Hukuk arama kapat (Direct)" sap2010:WorkflowViewState.IdRef="TryCatch_HukukKapatDirect">
                                                        <TryCatch.Try>
                                                          <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="Click kapat - hukuk arama (Direct cleanup)" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NClick_HukukKapatDirect" InteractionMode="SameAsCard" KeyModifiers="None" MouseButton="Left" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Version="V5">
                                                            <uix:NClick.Target>
                                                              <uix:TargetAnchorable ContentHash="u-BCVIKcV0e8SjISO9TuFA" ElementVisibilityArgument="Interactive" Guid="c1d2e3f4-a5b6-7890-cdef-1234567890d1" ImageBase64="PLACEHOLDER_KAPAT_IMG" Reference="1ko6nVJT7ESy3-uSXuZvmQ/Ry4cNN645E-JaaVAs7sN-Q" ScopeSelectorArgument="{SCOPE}" SearchSteps="Image" TargetType="ImageBased" Version="V6" WaitForReadyArgument="Interactive">
                                                                <uix:TargetAnchorable.PointOffset>
                                                                  <uix:PointOffset Position="TopRight" X="-15" Y="15" />
                                                                </uix:TargetAnchorable.PointOffset>
                                                              </uix:TargetAnchorable>
                                                            </uix:NClick.Target>
                                                          </uix:NClick>
                                                        </TryCatch.Try>
                                                        <TryCatch.Catches>
                                                          <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_HukukKapatDirect">
                                                            <ActivityAction x:TypeArguments="s:Exception">
                                                              <ActivityAction.Argument>
                                                                <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                              </ActivityAction.Argument>
                                                              <ui:LogMessage DisplayName="Log - Hukuk kapat tik hatasi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukKapatTikHataDirect" Level="Warn" Message="[&quot;Hukuk arama kapat tik hatasi (Direct): &quot; + exception.Message]" />
                                                            </ActivityAction>
                                                          </Catch>
                                                        </TryCatch.Catches>
                                                      </TryCatch>
                                                      <ui:UiElementExists DisplayName="Element Exists - is listesi (hukuk cleanup Direct)" Exists="[bool_IsListesiGorunurHukukCleanup]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiHukukCleanupDirect">
                                                        <ui:UiElementExists.Target>
                                                          <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java role='table' /&gt;" TimeoutMS="10000" />
                                                        </ui:UiElementExists.Target>
                                                      </ui:UiElementExists>
                                                      <If Condition="[bool_IsListesiGorunurHukukCleanup]" sap2010:WorkflowViewState.IdRef="If_HukukCleanupOkDirect">
                                                        <If.Then>
                                                          <ui:LogMessage DisplayName="Log - Hukuk arama temizlendi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukCleanupOkDirect" Level="Info" Message="[&quot;Hukuk arama ekrani kapatildi, is listesine donuldu (Direct). str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
                                                        </If.Then>
                                                        <If.Else>
                                                          <Sequence DisplayName="Hukuk cleanup basarisiz (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_HukukCleanupFailDirect">
                                                            <ui:LogMessage DisplayName="Log - Hukuk arama kapatilamadi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukCleanupFailDirect" Level="Error" Message="[&quot;Hukuk arama ekrani kapatilamadi, sonraki satira gecilmeyecek. (Direct) str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
                                                            <Assign DisplayName="Assign bool_SatirDongusuDevam=False (Direct cleanup)" sap2010:WorkflowViewState.IdRef="Assign_SatirDongusuDurDirect">
                                                              <Assign.To>
                                                                <OutArgument x:TypeArguments="x:Boolean">[bool_SatirDongusuDevam]</OutArgument>
                                                              </Assign.To>
                                                              <Assign.Value>
                                                                <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                              </Assign.Value>
                                                            </Assign>
                                                          </Sequence>
                                                        </If.Else>
                                                      </If>
                                                    </Sequence>
                                                  </If.Then>
                                                  <If.Else>
                                                    <Sequence DisplayName="Hukuk sonuc satiri yok (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_HukukSonucYokDirect">
                                                      <ui:LogMessage DisplayName="Log - Hukuk arama sonucu gorunmedi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukSonucYokDirect" Level="Warn" Message="[&quot;Hukuk arama sonrasi sonuc satiri gorunmedi (Direct); satir guvenli atlanacak. deneme=&quot; + int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString + &quot; beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo) + &quot; bool_EsasNoGuvenli=False&quot;]" />
                                                      <Assign DisplayName="Assign bool_SatirIslenebilir=False (sonuc yok) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_SatirIslenebilirSonucYokDirect">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:Boolean">[bool_SatirIslenebilir]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <TryCatch DisplayName="Hukuk arama kapat (Direct sonuc yok)" sap2010:WorkflowViewState.IdRef="TryCatch_HukukKapatDirectSonucYok">
                                                        <TryCatch.Try>
                                                          <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="Click kapat - hukuk arama (Direct sonuc yok)" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NClick_HukukKapatDirectSonucYok" InteractionMode="SameAsCard" KeyModifiers="None" MouseButton="Left" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Version="V5">
                                                            <uix:NClick.Target>
                                                              <uix:TargetAnchorable ContentHash="u-BCVIKcV0e8SjISO9TuFA" ElementVisibilityArgument="Interactive" Guid="c1d2e3f4-a5b6-7890-cdef-1234567890d2" ImageBase64="PLACEHOLDER_KAPAT_IMG2" Reference="1ko6nVJT7ESy3-uSXuZvmQ/Ry4cNN645E-JaaVAs7sN-Q" ScopeSelectorArgument="{SCOPE}" SearchSteps="Image" TargetType="ImageBased" Version="V6" WaitForReadyArgument="Interactive">
                                                                <uix:TargetAnchorable.PointOffset>
                                                                  <uix:PointOffset Position="TopRight" X="-15" Y="15" />
                                                                </uix:TargetAnchorable.PointOffset>
                                                              </uix:TargetAnchorable>
                                                            </uix:NClick.Target>
                                                          </uix:NClick>
                                                        </TryCatch.Try>
                                                        <TryCatch.Catches>
                                                          <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_HukukKapatDirectSonucYok">
                                                            <ActivityAction x:TypeArguments="s:Exception">
                                                              <ActivityAction.Argument>
                                                                <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                              </ActivityAction.Argument>
                                                              <ui:LogMessage DisplayName="Log - Hukuk kapat tik hatasi (Direct sonuc yok)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukKapatTikHataDirectSonucYok" Level="Warn" Message="[&quot;Hukuk arama kapat tik hatasi (Direct sonuc yok): &quot; + exception.Message]" />
                                                            </ActivityAction>
                                                          </Catch>
                                                        </TryCatch.Catches>
                                                      </TryCatch>
                                                      <ui:UiElementExists DisplayName="Element Exists - is listesi (hukuk cleanup Direct sonuc yok)" Exists="[bool_IsListesiGorunurHukukCleanup]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiHukukCleanupDirectSonucYok">
                                                        <ui:UiElementExists.Target>
                                                          <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java role='table' /&gt;" TimeoutMS="10000" />
                                                        </ui:UiElementExists.Target>
                                                      </ui:UiElementExists>
                                                      <If Condition="[bool_IsListesiGorunurHukukCleanup]" sap2010:WorkflowViewState.IdRef="If_HukukCleanupOkDirectSonucYok">
                                                        <If.Then>
                                                          <ui:LogMessage DisplayName="Log - Hukuk arama temizlendi (Direct sonuc yok)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukCleanupOkDirectSonucYok" Level="Info" Message="[&quot;Hukuk arama ekrani kapatildi, is listesine donuldu (Direct sonuc yok). str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
                                                        </If.Then>
                                                        <If.Else>
                                                          <Sequence DisplayName="Hukuk cleanup basarisiz (Direct sonuc yok)" sap2010:WorkflowViewState.IdRef="Sequence_HukukCleanupFailDirectSonucYok">
                                                            <ui:LogMessage DisplayName="Log - Hukuk arama kapatilamadi (Direct sonuc yok)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukCleanupFailDirectSonucYok" Level="Error" Message="[&quot;Hukuk arama ekrani kapatilamadi, sonraki satira gecilmeyecek. (Direct sonuc yok) str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
                                                            <Assign DisplayName="Assign bool_SatirDongusuDevam=False (Direct sonuc yok)" sap2010:WorkflowViewState.IdRef="Assign_SatirDongusuDurDirectSonucYok">
                                                              <Assign.To>
                                                                <OutArgument x:TypeArguments="x:Boolean">[bool_SatirDongusuDevam]</OutArgument>
                                                              </Assign.To>
                                                              <Assign.Value>
                                                                <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                              </Assign.Value>
                                                            </Assign>
                                                          </Sequence>
                                                        </If.Else>
                                                      </If>
                                                    </Sequence>
                                                  </If.Else>
                                                </If>
                                              </If.Else>
                                            </If>
                                          </Sequence>
                                        </If.Then>
                                      </If>
                                    </Sequence>
                                  </If.Then>
                                  <If.Else>
                                    <Sequence DisplayName="Hukuk arama acilmadi (Direct)" sap2010:WorkflowViewState.IdRef="Sequence_HukukAramaAcilmadiDirect">
                                      <ui:LogMessage DisplayName="Log - Hukuk arama ekrani acilmadi (Direct)" sap2010:WorkflowViewState.IdRef="LogMessage_HukukAramaAcilmadiDirect" Level="Warn" Message="[&quot;Hukuk arama ekrani acilmadi (Direct); yil/sira yazilmadi, satir guvenli atlanacak. str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
                                      <Assign DisplayName="Assign bool_SatirIslenebilir=False (hukuk acilmadi) (Direct)" sap2010:WorkflowViewState.IdRef="Assign_SatirIslenebilirHukukAcilmadiDirect">
                                        <Assign.To>
                                          <OutArgument x:TypeArguments="x:Boolean">[bool_SatirIslenebilir]</OutArgument>
                                        </Assign.To>
                                        <Assign.Value>
                                          <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                        </Assign.Value>
                                      </Assign>
                                    </Sequence>
                                  </If.Else>
                                </If>'''


def extract_kapat_image(text: str) -> str:
    m = re.search(
        r'sap2010:WorkflowViewState\.IdRef="NClick_HukukKapatDirect"[\s\S]*?ImageBase64="([^"]+)"',
        text,
    )
    if not m:
        raise RuntimeError("NClick_HukukKapatDirect ImageBase64 bulunamadi")
    return m.group(1)


def main() -> None:
    text = MAIN.read_text(encoding="utf-8")

    if "While_DirectEsasRetry" in text:
        print("Paket D zaten uygulanmis gorunuyor.")
        return

    img1 = extract_kapat_image(text)
    block = DIRECT_BLOCK.replace("PLACEHOLDER_KAPAT_IMG", img1).replace(
        "PLACEHOLDER_KAPAT_IMG2", img1
    )

    if NEW_VARS not in text:
        text = text.replace(
            '                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTTableRow" />',
            '                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTTableRow" />\n' + NEW_VARS,
            1,
        )

    nclick_pos = text.find('sap2010:WorkflowViewState.IdRef="NClick_2"')
    if nclick_pos < 0:
        raise RuntimeError("NClick_2 bulunamadi")
    start = text.find("</uix:NClick>", nclick_pos)
    if start < 0:
        raise RuntimeError("NClick_2 kapanisi bulunamadi")
    start = text.find("\n", start) + 1

    dongu_marker = 'sap2010:WorkflowViewState.IdRef="LogMessage_DirectHukukDonguDurdu"'
    dongu_pos = text.find(dongu_marker, start)
    if dongu_pos < 0:
        raise RuntimeError("LogMessage_DirectHukukDonguDurdu bulunamadi")
    end = text.rfind("</Sequence>", start, dongu_pos)
    if end < 0:
        raise RuntimeError("Sequence_SatirDongusuDevamDirectHukukThen kapanisi bulunamadi")

    text = text[:start] + block + "\n" + text[end:]

    # XML validation
    ET.fromstring(text.encode("utf-8"))

    ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', text)
    dupes = [k for k, v in Counter(ids).items() if v > 1]
    if dupes:
        raise RuntimeError(f"Duplicate IdRef: {dupes[:10]}")

    MAIN.write_text(text, encoding="utf-8", newline="\r\n")
    print("Paket D uygulandi.")
    print(f"Duplicate IdRef: OK ({len(ids)} IdRef)")


if __name__ == "__main__":
    main()
