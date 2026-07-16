# -*- coding: utf-8 -*-
"""home-fixes: Not Ekle GetText bounded retry, PT retry defaults, robot-stop log spam."""
from pathlib import Path

MAIN = Path(__file__).resolve().parent / "Main.xaml"
text = MAIN.read_text(encoding="utf-8")
orig = text


def must_contain(s: str, label: str) -> None:
    if s not in text:
        raise SystemExit(f"MISSING: {label}")


def replace_once(old: str, new: str, label: str) -> None:
    global text
    must_contain(old, label)
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Expected 1 occurrence for {label}, found {count}")
    text = text.replace(old, new, 1)
    print(f"OK: {label}")


# ---------------------------------------------------------------------------
# 1) Restore retry max defaults (apply-script evidence)
# ---------------------------------------------------------------------------
replace_once(
    '<Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTAktarMaxDeneme" />',
    '<Variable x:TypeArguments="x:Int32" Default="2" Name="int_PTAktarMaxDeneme" />',
    "restore int_PTAktarMaxDeneme=2",
)
replace_once(
    '<Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTKatipMaxRetry" />',
    '<Variable x:TypeArguments="x:Int32" Default="3" Name="int_PTKatipMaxRetry" />',
    "restore int_PTKatipMaxRetry=3",
)

# ---------------------------------------------------------------------------
# 2) Not Ekle variables for bounded GetText retry
# ---------------------------------------------------------------------------
replace_once(
    '                      <Variable x:TypeArguments="x:String" Name="str_NotMetniNorm" />\n',
    '                      <Variable x:TypeArguments="x:String" Name="str_NotMetniNorm" />\n'
    '                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_NotMetniDeneme" />\n'
    '                      <Variable x:TypeArguments="x:Int32" Default="7" Name="int_NotMetniMaxDeneme" />\n'
    '                      <Variable x:TypeArguments="x:Boolean" Default="True" Name="bool_NotMetniRetryDevam" />\n',
    "add NotMetni retry vars",
)

# Robot-stop summary flag (Sequence_2 / robot scope)
replace_once(
    '              <Variable x:TypeArguments="x:Boolean" Default="True" Name="bool_RobotDevam" />\n',
    '              <Variable x:TypeArguments="x:Boolean" Default="True" Name="bool_RobotDevam" />\n'
    '              <Variable x:TypeArguments="x:Boolean" Default="False" Name="bool_RobotDurduOzetYazildi" />\n',
    "add bool_RobotDurduOzetYazildi",
)

# ---------------------------------------------------------------------------
# 3) Wrap NGetText_3 in bounded retry (keep Target/TextString untouched)
# ---------------------------------------------------------------------------
OLD_GETTEXT_BLOCK = """                                                      <ui:LogMessage DisplayName="OLAY - NotEkleCheckboxTiklandi" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="LogMessage_NotEkleCheckboxTiklandi" Level="Info" Message="[&quot;OLAY | Olay=NotEkleCheckboxTiklandi | SatirSirasi=&quot; + SatirSirasi.ToString + &quot; | DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya) + &quot;&quot;]" />
                                                      <uix:NGetText DisplayName="Get Text - Not metni" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="488,143" sap2010:WorkflowViewState.IdRef="NGetText_3" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_NotMetni]" Version="V5">
                                                        <uix:NGetText.Target>
                                                          <uix:TargetAnchorable ContentHash="88Py3Dg9eUCPlU02VdEW3w" DesignTimeRectangle="15, 626, 321, 68" ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="&lt;java name='Birim Gelen Evrak Kayıt İşlemleri (EVR_GNL_004)' role='internal frame' /&gt;&lt;java hasTableAncestor='0' role='page tab list' /&gt;&lt;java name='Notlar (1)' role='page tab' /&gt;&lt;java cls='FormattedTextArea' idx='2' role='text' /&gt;" Guid="47e8ba1a-b7cb-4f87-8b37-3899bddd2fdb" InformativeScreenshot="328dbe77f26a25accfee62c61b3e43af.jpg" Reference="1ko6nVJT7ESy3-uSXuZvmQ/uVG_ybNkLkCAkYxzpICzMQ" ScopeSelectorArgument="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*' /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                        </uix:NGetText.Target>
                                                      </uix:NGetText>
                                                      <Assign DisplayName="Assign str_NotMetniNorm (Trim + CRLF)" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotMetniNorm">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:String">[str_NotMetniNorm]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:String">[If(String.IsNullOrEmpty(str_NotMetni), String.Empty, str_NotMetni.Replace(Chr(13), String.Empty).Replace(Chr(10), String.Empty).Trim())]</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <Assign DisplayName="Assign bool_NotEkleHazir (NotMetniDogrulandi)" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotEkleHazirMetin">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:Boolean">[bool_NotEkleHazir]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:Boolean">[String.Equals(str_NotMetniNorm, "İlgisi nedeniyle gönderilmiştir.", StringComparison.Ordinal)]</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <Assign DisplayName="Assign str_NotEkleSonuc (metin)" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotEkleSonucMetin">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:String">[str_NotEkleSonuc]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:String">[If(bool_NotEkleHazir, "NotMetniDogrulandi", "NotMetniDogrulanmadi")]</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <ui:LogMessage DisplayName="OLAY - NotMetniDogrulandi" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="LogMessage_NotMetniDogrulandi" Level="Info" Message="[&quot;OLAY | Olay=NotMetniDogrulandi | Sonuc=&quot; + bool_NotEkleHazir.ToString + &quot; | MetinNorm=&quot; + If(String.IsNullOrEmpty(str_NotMetniNorm), &quot;(bos)&quot;, str_NotMetniNorm) + &quot; | SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;]" />"""

NEW_GETTEXT_BLOCK = """                                                      <ui:LogMessage DisplayName="OLAY - NotEkleCheckboxTiklandi" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="LogMessage_NotEkleCheckboxTiklandi" Level="Info" Message="[&quot;OLAY | Olay=NotEkleCheckboxTiklandi | SatirSirasi=&quot; + SatirSirasi.ToString + &quot; | DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya) + &quot;&quot;]" />
                                                      <Assign DisplayName="Assign bool_NotEkleHazir=False (retry basi)" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotEkleHazirReset">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:Boolean">[bool_NotEkleHazir]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <Assign DisplayName="Assign int_NotMetniDeneme=0" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotMetniDenemeReset">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:Int32">[int_NotMetniDeneme]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:Int32">0</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <Assign DisplayName="Assign bool_NotMetniRetryDevam=True" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotMetniRetryDevamTrue">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:Boolean">[bool_NotMetniRetryDevam]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:Boolean">True</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <If Condition="[int_NotMetniMaxDeneme &lt;= 0]" sap:VirtualizedContainerService.HintSize="488,280" sap2010:WorkflowViewState.IdRef="If_NotMetniMaxDenemeGecersiz">
                                                        <If.Then>
                                                          <Sequence DisplayName="NotMetni retry konfigurasyon hatasi" sap:VirtualizedContainerService.HintSize="454,166" sap2010:WorkflowViewState.IdRef="Sequence_NotMetniMaxDenemeGecersiz">
                                                            <ui:LogMessage DisplayName="KRITIK - NotMetniRetryKonfigurasyonuGecersiz" sap:VirtualizedContainerService.HintSize="420,166" sap2010:WorkflowViewState.IdRef="LogMessage_NotMetniRetryKonfigGecersiz" Level="Error" Message="[&quot;KRITIK | NotMetniRetryKonfigurasyonuGecersiz | MaxDeneme=&quot; + int_NotMetniMaxDeneme.ToString + &quot; | SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;]" />
                                                            <Assign DisplayName="Assign bool_NotMetniRetryDevam=False (konfig)" sap:VirtualizedContainerService.HintSize="420,166" sap2010:WorkflowViewState.IdRef="Assign_NotMetniRetryDevamFalseKonfig">
                                                              <Assign.To>
                                                                <OutArgument x:TypeArguments="x:Boolean">[bool_NotMetniRetryDevam]</OutArgument>
                                                              </Assign.To>
                                                              <Assign.Value>
                                                                <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                              </Assign.Value>
                                                            </Assign>
                                                          </Sequence>
                                                        </If.Then>
                                                      </If>
                                                      <While sap:VirtualizedContainerService.HintSize="488,1400" sap2010:WorkflowViewState.IdRef="While_NotMetniRetry" Condition="[bool_NotMetniRetryDevam AndAlso int_NotMetniDeneme &lt; int_NotMetniMaxDeneme]">
                                                        <Sequence DisplayName="Not metni GetText retry govdesi" sap:VirtualizedContainerService.HintSize="454,1280" sap2010:WorkflowViewState.IdRef="Sequence_NotMetniRetryBody">
                                                          <Assign DisplayName="Assign int_NotMetniDeneme++" sap:VirtualizedContainerService.HintSize="420,175" sap2010:WorkflowViewState.IdRef="Assign_NotMetniDenemeInc">
                                                            <Assign.To>
                                                              <OutArgument x:TypeArguments="x:Int32">[int_NotMetniDeneme]</OutArgument>
                                                            </Assign.To>
                                                            <Assign.Value>
                                                              <InArgument x:TypeArguments="x:Int32">[int_NotMetniDeneme + 1]</InArgument>
                                                            </Assign.Value>
                                                          </Assign>
                                                          <Assign DisplayName="Assign str_NotMetni bos (GetText oncesi)" sap:VirtualizedContainerService.HintSize="420,175" sap2010:WorkflowViewState.IdRef="Assign_NotMetniBos">
                                                            <Assign.To>
                                                              <OutArgument x:TypeArguments="x:String">[str_NotMetni]</OutArgument>
                                                            </Assign.To>
                                                            <Assign.Value>
                                                              <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
                                                            </Assign.Value>
                                                          </Assign>
                                                          <uix:NGetText DisplayName="Get Text - Not metni" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="420,143" sap2010:WorkflowViewState.IdRef="NGetText_3" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_NotMetni]" Version="V5">
                                                            <uix:NGetText.Target>
                                                              <uix:TargetAnchorable ContentHash="88Py3Dg9eUCPlU02VdEW3w" DesignTimeRectangle="15, 626, 321, 68" ElementType="InputBox" ElementVisibilityArgument="Interactive" FullSelectorArgument="&lt;java name='Birim Gelen Evrak Kayıt İşlemleri (EVR_GNL_004)' role='internal frame' /&gt;&lt;java hasTableAncestor='0' role='page tab list' /&gt;&lt;java name='Notlar (1)' role='page tab' /&gt;&lt;java cls='FormattedTextArea' idx='2' role='text' /&gt;" Guid="47e8ba1a-b7cb-4f87-8b37-3899bddd2fdb" InformativeScreenshot="328dbe77f26a25accfee62c61b3e43af.jpg" Reference="1ko6nVJT7ESy3-uSXuZvmQ/uVG_ybNkLkCAkYxzpICzMQ" ScopeSelectorArgument="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*' /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                                            </uix:NGetText.Target>
                                                          </uix:NGetText>
                                                          <Assign DisplayName="Assign str_NotMetniNorm (Trim + CRLF + NBSP/tab)" sap:VirtualizedContainerService.HintSize="420,175" sap2010:WorkflowViewState.IdRef="Assign_NotMetniNorm">
                                                            <Assign.To>
                                                              <OutArgument x:TypeArguments="x:String">[str_NotMetniNorm]</OutArgument>
                                                            </Assign.To>
                                                            <Assign.Value>
                                                              <InArgument x:TypeArguments="x:String">[If(String.IsNullOrEmpty(str_NotMetni), String.Empty, System.Text.RegularExpressions.Regex.Replace(str_NotMetni.Replace(Chr(13), String.Empty).Replace(Chr(10), String.Empty).Replace(ChrW(160), " ").Replace(Chr(9), " ").Trim(), " +", " "))]</InArgument>
                                                            </Assign.Value>
                                                          </Assign>
                                                          <Assign DisplayName="Assign bool_NotEkleHazir (NotMetniDogrulandi)" sap:VirtualizedContainerService.HintSize="420,175" sap2010:WorkflowViewState.IdRef="Assign_NotEkleHazirMetin">
                                                            <Assign.To>
                                                              <OutArgument x:TypeArguments="x:Boolean">[bool_NotEkleHazir]</OutArgument>
                                                            </Assign.To>
                                                            <Assign.Value>
                                                              <InArgument x:TypeArguments="x:Boolean">[String.Equals(str_NotMetniNorm, "İlgisi nedeniyle gönderilmiştir.", StringComparison.Ordinal)]</InArgument>
                                                            </Assign.Value>
                                                          </Assign>
                                                          <If Condition="[bool_NotEkleHazir]" sap:VirtualizedContainerService.HintSize="420,401" sap2010:WorkflowViewState.IdRef="If_NotMetniRetryStopOk">
                                                            <If.Then>
                                                              <Assign DisplayName="Assign bool_NotMetniRetryDevam=False (eslesti)" sap:VirtualizedContainerService.HintSize="386,166" sap2010:WorkflowViewState.IdRef="Assign_NotMetniRetryDevamFalseOk">
                                                                <Assign.To>
                                                                  <OutArgument x:TypeArguments="x:Boolean">[bool_NotMetniRetryDevam]</OutArgument>
                                                                </Assign.To>
                                                                <Assign.Value>
                                                                  <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                                </Assign.Value>
                                                              </Assign>
                                                            </If.Then>
                                                            <If.Else>
                                                              <If Condition="[int_NotMetniDeneme &lt; int_NotMetniMaxDeneme]" sap:VirtualizedContainerService.HintSize="386,280" sap2010:WorkflowViewState.IdRef="If_NotMetniRetryDelay">
                                                                <If.Then>
                                                                  <Delay Duration="00:00:00.400" sap:VirtualizedContainerService.HintSize="352,57" sap2010:WorkflowViewState.IdRef="Delay_NotMetniRetry" />
                                                                </If.Then>
                                                                <If.Else>
                                                                  <Assign DisplayName="Assign bool_NotMetniRetryDevam=False (max)" sap:VirtualizedContainerService.HintSize="352,166" sap2010:WorkflowViewState.IdRef="Assign_NotMetniRetryDevamFalseMax">
                                                                    <Assign.To>
                                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_NotMetniRetryDevam]</OutArgument>
                                                                    </Assign.To>
                                                                    <Assign.Value>
                                                                      <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                                    </Assign.Value>
                                                                  </Assign>
                                                                </If.Else>
                                                              </If>
                                                            </If.Else>
                                                          </If>
                                                        </Sequence>
                                                      </While>
                                                      <Assign DisplayName="Assign str_NotEkleSonuc (metin)" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="Assign_NotEkleSonucMetin">
                                                        <Assign.To>
                                                          <OutArgument x:TypeArguments="x:String">[str_NotEkleSonuc]</OutArgument>
                                                        </Assign.To>
                                                        <Assign.Value>
                                                          <InArgument x:TypeArguments="x:String">[If(bool_NotEkleHazir, "NotMetniDogrulandi", "NotMetniDogrulanmadi")]</InArgument>
                                                        </Assign.Value>
                                                      </Assign>
                                                      <ui:LogMessage DisplayName="OLAY - NotMetniTani" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="LogMessage_NotMetniTani" Level="Info" Message="[&quot;OLAY | Olay=NotMetniTani | NotMetniRaw=&quot; + If(String.IsNullOrEmpty(str_NotMetni), &quot;(bos)&quot;, str_NotMetni) + &quot; | NotMetniRawLength=&quot; + If(str_NotMetni Is Nothing, 0, str_NotMetni.Length).ToString + &quot; | NotMetniNorm=&quot; + If(String.IsNullOrEmpty(str_NotMetniNorm), &quot;(bos)&quot;, str_NotMetniNorm) + &quot; | NotMetniNormLength=&quot; + If(str_NotMetniNorm Is Nothing, 0, str_NotMetniNorm.Length).ToString + &quot; | BeklenenNot=İlgisi nedeniyle gönderilmiştir. | BeklenenLength=&quot; + (&quot;İlgisi nedeniyle gönderilmiştir.&quot;).Length.ToString + &quot; | NotMetniDogrulandi=&quot; + bool_NotEkleHazir.ToString + &quot; | NotMetniCharCodes=&quot; + If(String.IsNullOrEmpty(str_NotMetni), &quot;(bos)&quot;, String.Join(&quot;,&quot;, str_NotMetni.Take(80).Select(Function(ch) AscW(ch).ToString()))) + &quot; | Deneme=&quot; + int_NotMetniDeneme.ToString + &quot;/&quot; + int_NotMetniMaxDeneme.ToString + &quot; | SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;]" />
                                                      <ui:LogMessage DisplayName="OLAY - NotMetniDogrulandi" sap:VirtualizedContainerService.HintSize="488,175" sap2010:WorkflowViewState.IdRef="LogMessage_NotMetniDogrulandi" Level="Info" Message="[&quot;OLAY | Olay=NotMetniDogrulandi | Sonuc=&quot; + bool_NotEkleHazir.ToString + &quot; | MetinNorm=&quot; + If(String.IsNullOrEmpty(str_NotMetniNorm), &quot;(bos)&quot;, str_NotMetniNorm) + &quot; | SatirSirasi=&quot; + SatirSirasi.ToString + &quot; | Deneme=&quot; + int_NotMetniDeneme.ToString + &quot;/&quot; + int_NotMetniMaxDeneme.ToString + &quot;&quot;]" />"""

replace_once(OLD_GETTEXT_BLOCK, NEW_GETTEXT_BLOCK, "Not Ekle GetText bounded retry + tani log")

# Update PERF RetryCount for Not Ekle
replace_once(
    ' | RetryCount=&quot; + &quot;0&quot; + &quot; | Sonuc=&quot; + If(String.IsNullOrEmpty(str_NotEkleSonuc), &quot;(bos)&quot;, str_NotEkleSonuc) + &quot; | ClickYapildi=&quot; + bool_NotEkleClickYapildi.ToString + &quot; | NotMetniDogrulandi=&quot; + bool_NotEkleHazir.ToString + &quot;&quot;]" />',
    ' | RetryCount=&quot; + int_NotMetniDeneme.ToString + &quot;/&quot; + int_NotMetniMaxDeneme.ToString + &quot; | Sonuc=&quot; + If(String.IsNullOrEmpty(str_NotEkleSonuc), &quot;(bos)&quot;, str_NotEkleSonuc) + &quot; | ClickYapildi=&quot; + bool_NotEkleClickYapildi.ToString + &quot; | NotMetniDogrulandi=&quot; + bool_NotEkleHazir.ToString + &quot;&quot;]" />',
    "PERF NotEkle RetryCount",
)

# ---------------------------------------------------------------------------
# 4) PT Katip MaxRetry <= 0 config error (before While)
# ---------------------------------------------------------------------------
PT_WHILE = '                                                            <While sap2010:WorkflowViewState.IdRef="While_PTKatipLabelRetry" Condition="[bool_PTKatipRetryDevam AndAlso int_PTKatipRetrySayisi &lt; int_PTKatipMaxRetry]">'
PT_KONFIG = """                                                            <If Condition="[int_PTKatipMaxRetry &lt;= 0]" sap2010:WorkflowViewState.IdRef="If_PTKatipMaxRetryGecersiz">
                                                              <If.Then>
                                                                <Sequence DisplayName="PT katip retry konfigurasyon hatasi" sap2010:WorkflowViewState.IdRef="Sequence_PTKatipMaxRetryGecersiz">
                                                                  <ui:LogMessage DisplayName="KRITIK - PTKatipRetryKonfigurasyonuGecersiz" sap2010:WorkflowViewState.IdRef="LogMessage_PTKatipRetryKonfigGecersiz" Level="Error" Message="[&quot;KRITIK | PTKatipRetryKonfigurasyonuGecersiz | MaxDeneme=&quot; + int_PTKatipMaxRetry.ToString + &quot; | SatirSirasi=&quot; + SatirSirasi.ToString + &quot; | DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya) + &quot;&quot;]" />
                                                                  <Assign DisplayName="Assign bool_PTKatipRetryDevam=False (konfig)" sap2010:WorkflowViewState.IdRef="Assign_PTKatipRetryDevamFalseKonfig">
                                                                    <Assign.To>
                                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_PTKatipRetryDevam]</OutArgument>
                                                                    </Assign.To>
                                                                    <Assign.Value>
                                                                      <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                                    </Assign.Value>
                                                                  </Assign>
                                                                </Sequence>
                                                              </If.Then>
                                                            </If>
                                                            <If Condition="[int_PTAktarMaxDeneme &lt;= 0]" sap2010:WorkflowViewState.IdRef="If_PTAktarMaxDenemeGecersiz">
                                                              <If.Then>
                                                                <ui:LogMessage DisplayName="KRITIK - PTAktarRetryKonfigurasyonuGecersiz" sap2010:WorkflowViewState.IdRef="LogMessage_PTAktarRetryKonfigGecersiz" Level="Error" Message="[&quot;KRITIK | PTAktarRetryKonfigurasyonuGecersiz | MaxDeneme=&quot; + int_PTAktarMaxDeneme.ToString + &quot; | SatirSirasi=&quot; + SatirSirasi.ToString + &quot; | DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya) + &quot;&quot;]" />
                                                              </If.Then>
                                                            </If>
""" + PT_WHILE

replace_once(PT_WHILE, PT_KONFIG, "PT retry max config guards")

# ---------------------------------------------------------------------------
# 5) Robot stop log spam: one summary, then no-op
# ---------------------------------------------------------------------------
OLD_ROBOT_ELSE = """                      <If.Else>
                        <ui:LogMessage DisplayName="Log - Robot durdu, satir atlandi" sap:VirtualizedContainerService.HintSize="862,143" sap2010:WorkflowViewState.IdRef="LogMessage_RobotDurduSatirAtla" Level="Error" Message="[&quot;Robot durduruldu (bool_RobotDevam=False); satir islenmedi. Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya)]" />
                      </If.Else>"""

NEW_ROBOT_ELSE = """                      <If.Else>
                        <Sequence DisplayName="Robot durdu - satir no-op" sap:VirtualizedContainerService.HintSize="862,401" sap2010:WorkflowViewState.IdRef="Sequence_RobotDurduSatirNoOp">
                          <If Condition="[Not bool_RobotDurduOzetYazildi]" sap:VirtualizedContainerService.HintSize="828,280" sap2010:WorkflowViewState.IdRef="If_RobotDurduOzetLog">
                            <If.Then>
                              <Sequence DisplayName="Robot durdu ozet log" sap:VirtualizedContainerService.HintSize="450,280" sap2010:WorkflowViewState.IdRef="Sequence_RobotDurduOzetLog">
                                <ui:LogMessage DisplayName="Log - Robot durdu, kalan satirlar" sap:VirtualizedContainerService.HintSize="416,175" sap2010:WorkflowViewState.IdRef="LogMessage_RobotDurduSatirAtla" Level="Error" Message="[&quot;Robot durduruldu; kalan satırlar işlenmedi. KalanSatirSayisi=&quot; + If(DosyaListesi Is Nothing, 0, Math.Max(0, DosyaListesi.Rows.Count - SatirSirasi)).ToString + &quot; | bool_RobotDevam=False&quot;]" />
                                <Assign DisplayName="Assign bool_RobotDurduOzetYazildi=True" sap:VirtualizedContainerService.HintSize="416,166" sap2010:WorkflowViewState.IdRef="Assign_RobotDurduOzetYazildi">
                                  <Assign.To>
                                    <OutArgument x:TypeArguments="x:Boolean">[bool_RobotDurduOzetYazildi]</OutArgument>
                                  </Assign.To>
                                  <Assign.Value>
                                    <InArgument x:TypeArguments="x:Boolean">True</InArgument>
                                  </Assign.Value>
                                </Assign>
                              </Sequence>
                            </If.Then>
                          </If>
                        </Sequence>
                      </If.Else>"""

replace_once(OLD_ROBOT_ELSE, NEW_ROBOT_ELSE, "robot stop log spam fix")

if text == orig:
    raise SystemExit("No changes applied")

MAIN.write_text(text, encoding="utf-8", newline="\n")
print(f"Wrote {MAIN} ({len(text)} chars)")
print("DONE")
