# -*- coding: utf-8 -*-
"""Apply Faz 3.0+3.1+3.2: While retry skeleton, screen state check, hukuk recovery."""
import re
import xml.etree.ElementTree as ET

path = r"c:\Users\ab292500\Documents\UiPath\Sanal_Katip\Main.xaml"
with open(path, encoding="utf-8") as f:
    content = f.read()

# --- 1. bool_RobotDevam at Sequence_2 ---
if "bool_RobotDevam" not in content:
    content = content.replace(
        '<Variable x:TypeArguments="x:Boolean" Default="True" Name="bool_SatirDongusuDevam" />',
        '<Variable x:TypeArguments="x:Boolean" Default="True" Name="bool_SatirDongusuDevam" />\n'
        '              <Variable x:TypeArguments="x:Boolean" Default="True" Name="bool_RobotDevam" />',
        1,
    )

# --- 2. Sequence_9 variables ---
new_vars = """                      <Variable x:TypeArguments="x:String" Name="str_SatirAnahtarDosya" />
                      <Variable x:TypeArguments="x:String" Name="str_SatirAnahtarAciklama" />
                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_SatirDenemeSayisi" />
                      <Variable x:TypeArguments="x:Int32" Default="2" Name="int_SatirMaxDeneme" />
                      <Variable x:TypeArguments="x:Boolean" Default="False" Name="bool_SatirTamamlandi" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_IsListesiGorunurSatirSonu" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_HukukAcikSatirSonu" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_IsAktarimiAcikSatirSonu" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_YonlendirAcikSatirSonu" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_PopupAcikSatirSonu" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_EkranTemizSatirSonu" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_RecoveryHukukOk" />"""

if "str_SatirAnahtarDosya" not in content:
    content = content.replace(
        '                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTTableRow" />',
        new_vars + "\n                      <Variable x:TypeArguments=\"x:Int32\" Default=\"0\" Name=\"int_PTTableRow\" />",
        1,
    )

# --- 3. Snapshot + While wrapper before If_SatirIslenecek ---
anchor_before_satir_isle = (
    '                    </If>\n'
    '                    <If Condition="[bool_SatirIslenebilir]" sap:VirtualizedContainerService.HintSize="596,11965" sap2010:WorkflowViewState.IdRef="If_SatirIslenecek">'
)

snapshot_and_while_open = """                    </If>
                    <Assign DisplayName="Assign str_SatirAnahtarDosya (snapshot)" sap2010:WorkflowViewState.IdRef="Assign_SatirAnahtarDosya">
                      <Assign.To>
                        <OutArgument x:TypeArguments="x:String">[str_SatirAnahtarDosya]</OutArgument>
                      </Assign.To>
                      <Assign.Value>
                        <InArgument x:TypeArguments="x:String">[If(String.IsNullOrWhiteSpace(str_DosyaNo), String.Empty, str_DosyaNo.Trim())]</InArgument>
                      </Assign.Value>
                    </Assign>
                    <Assign DisplayName="Assign str_SatirAnahtarAciklama (snapshot)" sap2010:WorkflowViewState.IdRef="Assign_SatirAnahtarAciklama">
                      <Assign.To>
                        <OutArgument x:TypeArguments="x:String">[str_SatirAnahtarAciklama]</OutArgument>
                      </Assign.To>
                      <Assign.Value>
                        <InArgument x:TypeArguments="x:String">[If(String.IsNullOrWhiteSpace(str_Aciklama), String.Empty, str_Aciklama.Trim())]</InArgument>
                      </Assign.Value>
                    </Assign>
                    <Assign DisplayName="Assign int_SatirDenemeSayisi=0 (satir basi)" sap2010:WorkflowViewState.IdRef="Assign_SatirDenemeReset">
                      <Assign.To>
                        <OutArgument x:TypeArguments="x:Int32">[int_SatirDenemeSayisi]</OutArgument>
                      </Assign.To>
                      <Assign.Value>
                        <InArgument x:TypeArguments="x:Int32">0</InArgument>
                      </Assign.Value>
                    </Assign>
                    <Assign DisplayName="Assign bool_SatirTamamlandi=False (satir basi)" sap2010:WorkflowViewState.IdRef="Assign_SatirTamamlandiReset">
                      <Assign.To>
                        <OutArgument x:TypeArguments="x:Boolean">[bool_SatirTamamlandi]</OutArgument>
                      </Assign.To>
                      <Assign.Value>
                        <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                      </Assign.Value>
                    </Assign>
                    <If Condition="[bool_RobotDevam]" sap2010:WorkflowViewState.IdRef="If_RobotDevamSatir">
                      <If.Then>
                        <While sap2010:WorkflowViewState.IdRef="While_SatirRetry" Condition="[Not bool_SatirTamamlandi AndAlso int_SatirDenemeSayisi &lt; int_SatirMaxDeneme]">
                          <While.Body>
                            <Sequence DisplayName="Satir retry govdesi (Faz 3)" sap2010:WorkflowViewState.IdRef="Sequence_SatirRetryBody">
                              <If Condition="[int_SatirDenemeSayisi &gt; 0]" sap2010:WorkflowViewState.IdRef="If_SatirRetryLog">
                                <If.Then>
                                  <ui:LogMessage DisplayName="Log - Satir yeniden deneniyor (Faz 3)" sap2010:WorkflowViewState.IdRef="LogMessage_SatirRetry" Level="Warn" Message="[&quot;Satir yeniden deneniyor (Faz 3). Deneme=&quot; + (int_SatirDenemeSayisi + 1).ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString + &quot; Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya) + &quot; Aciklama=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarAciklama), &quot;(bos)&quot;, str_SatirAnahtarAciklama)]" />
                                </If.Then>
                              </If>
                              <Assign DisplayName="Assign bool_SatirDongusuDevam=True (retry iterasyon)" sap2010:WorkflowViewState.IdRef="Assign_SatirDongusuDevamResetIter">
                                <Assign.To>
                                  <OutArgument x:TypeArguments="x:Boolean">[bool_SatirDongusuDevam]</OutArgument>
                                </Assign.To>
                                <Assign.Value>
                                  <InArgument x:TypeArguments="x:Boolean">True</InArgument>
                                </Assign.Value>
                              </Assign>
                    <If Condition="[bool_SatirIslenebilir]" sap:VirtualizedContainerService.HintSize="596,11965" sap2010:WorkflowViewState.IdRef="If_SatirIslenecek">"""

if "While_SatirRetry" not in content:
    if anchor_before_satir_isle not in content:
        raise SystemExit("ERROR: anchor before If_SatirIslenecek not found")
    content = content.replace(anchor_before_satir_isle, snapshot_and_while_open, 1)

# --- 4. End of row: satir sonu + close While ---
anchor_end_satir_isle = (
    '                      </If.Else>\n'
    '                    </If>\n'
    '                  </Sequence>\n'
    '                </ActivityAction>'
)

satir_sonu_close = """                      </If.Else>
                    </If>
                                            <Sequence DisplayName="Satir sonu ekran-state (Faz 3)" sap2010:WorkflowViewState.IdRef="Sequence_SatirSonuEkranState">
                                              <ui:UiElementExists DisplayName="Element Exists - is listesi (satir sonu)" Exists="[bool_IsListesiGorunurSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiSatirSonu">
                                                <ui:UiElementExists.Target>
                                                  <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java role='table' /&gt;" TimeoutMS="15000" />
                                                </ui:UiElementExists.Target>
                                              </ui:UiElementExists>
                                              <ui:UiElementExists DisplayName="Element Exists - Hukuk arama acik (satir sonu)" Exists="[bool_HukukAcikSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_HukukAcikSatirSonu">
                                                <ui:UiElementExists.Target>
                                                  <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;" TimeoutMS="3000" />
                                                </ui:UiElementExists.Target>
                                              </ui:UiElementExists>
                                              <ui:UiElementExists DisplayName="Element Exists - Is Aktarimi acik (satir sonu)" Exists="[bool_IsAktarimiAcikSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsAktarimiAcikSatirSonu">
                                                <ui:UiElementExists.Target>
                                                  <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java name='İş Aktarımı' role='internal frame' /&gt;" TimeoutMS="3000" />
                                                </ui:UiElementExists.Target>
                                              </ui:UiElementExists>
                                              <ui:UiElementExists DisplayName="Element Exists - Isi Yonlendir acik (satir sonu)" Exists="[bool_YonlendirAcikSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_YonlendirAcikSatirSonu">
                                                <ui:UiElementExists.Target>
                                                  <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='Birim Gelen Evrak Kayıt İşlemleri (EVR_GNL_004)' role='internal frame' /&gt;&lt;java name='İş Akışı Durumu' role='internal frame' /&gt;" TimeoutMS="3000" />
                                                </ui:UiElementExists.Target>
                                              </ui:UiElementExists>
                                              <ui:UiElementExists DisplayName="Element Exists - popup Evet/Tamam (satir sonu)" Exists="[bool_PopupAcikSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_PopupAcikSatirSonu">
                                                <ui:UiElementExists.Target>
                                                  <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='Dikkat!' role='internal frame' /&gt;" TimeoutMS="2000" />
                                                </ui:UiElementExists.Target>
                                              </ui:UiElementExists>
                                              <Assign DisplayName="Assign bool_EkranTemizSatirSonu" sap2010:WorkflowViewState.IdRef="Assign_EkranTemizSatirSonu">
                                                <Assign.To>
                                                  <OutArgument x:TypeArguments="x:Boolean">[bool_EkranTemizSatirSonu]</OutArgument>
                                                </Assign.To>
                                                <Assign.Value>
                                                  <InArgument x:TypeArguments="x:Boolean">[bool_IsListesiGorunurSatirSonu AndAlso Not bool_HukukAcikSatirSonu AndAlso Not bool_IsAktarimiAcikSatirSonu AndAlso Not bool_YonlendirAcikSatirSonu AndAlso Not bool_PopupAcikSatirSonu]</InArgument>
                                                </Assign.Value>
                                              </Assign>
                                              <If Condition="[bool_EkranTemizSatirSonu]" sap2010:WorkflowViewState.IdRef="If_EkranTemizSatirSonu">
                                                <If.Then>
                                                  <Assign DisplayName="Assign bool_SatirTamamlandi=True (ekran temiz)" sap2010:WorkflowViewState.IdRef="Assign_SatirTamamlandiOk">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Boolean">[bool_SatirTamamlandi]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Boolean">True</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                </If.Then>
                                                <If.Else>
                                                  <If Condition="[bool_HukukAcikSatirSonu]" sap2010:WorkflowViewState.IdRef="If_HukukAcikRecovery">
                                                    <If.Then>
                                                      <Sequence DisplayName="Hukuk arama recovery (Faz 3)" sap2010:WorkflowViewState.IdRef="Sequence_RecoveryHukukFaz3">
                                                        <ui:LogMessage DisplayName="Log - Hukuk arama recovery basladi" sap2010:WorkflowViewState.IdRef="LogMessage_RecoveryHukukBasla" Level="Warn" Message="[&quot;Hukuk arama ekrani acik kaldi; recovery basladi. Deneme=&quot; + (int_SatirDenemeSayisi + 1).ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString + &quot; Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya)]" />
                                                        <TryCatch DisplayName="Hukuk arama kapat (Faz 3 recovery)" sap2010:WorkflowViewState.IdRef="TryCatch_RecoveryHukukKapat">
                                                          <TryCatch.Try>
                                                            <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="Click kapat - hukuk arama (Faz 3 recovery)" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NClick_RecoveryHukukKapat" InteractionMode="SameAsCard" KeyModifiers="None" MouseButton="Left" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" Version="V5">
                                                              <uix:NClick.Target>
                                                                <uix:TargetAnchorable ContentHash="u-BCVIKcV0e8SjISO9TuFA" ElementVisibilityArgument="Interactive" Guid="f3a4b5c6-d7e8-9012-abcd-ef123456789f3" ImageBase64="iVBORw0KGgoAAAANSUhEUgAAACIAAAAbCAYAAAAZMl2nAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAOsSURBVEhLxZZtT1tlHMbvz+EL4xs/hGYvjR9AmQmwraAUBuFR3IZmLi6ZWZzTGOMDCdO92CJGjEZlbTcrY0ultKVPJ2UtUMop7UDa4WhlwTG2y1x3ueuhHblLlsA/+eWc3vyv37nSUoLAPs/W1pYkGk3hyy9G0Np6BplMBiKeWMR+kV7M417+bxQL/8gyPFNlhNsdxn7i988iEjGRzfxVLnP+/BDE98M3USvfvfTKM6NcLGUYJpaWVuVrcfXKGGqBElz+BE9uXsVm0onNvBObKw483GbXe+4lnTLHPD3KeW3UB8NYwPitKMSPIx7oYHj9wvt48NmHkqLr2z2jsvTQp9xeb6xU5OefvNDBYOGDE1g7dxoPLp7DxjefojjyFQq/DmF1dAj3rl3a9Z573GeOeXroU26XM4yJyTjEL79NQgeDuXf7sXJ6APfPvofiR2fx6vPPSfKDHyM3dBGrX1+oulc73GeOeXros/plkVGHFzoYXO7vwfKJt5E72Y/cwMny3wU+aOXMQBU8V8N95pinhz6rXxZxunzQwWC2uwvZd3qw3Ncjr9bhQ3mmsJbgWHP00Odw+eC47pNFvL44xA13ADoYNNuPI93ViWxfF7KU9nbveJgs09tdXaK3u0Rfl8zTQ9+N36dw3R2AwzUJnz8BMTYegg5ZpNWOdEcHMp2dO7BOZYnKXebpoW9sPLxNCP6pBMRtjwEdDM61tCDdbofZ2V7F06ZyhzBPD323PVHckhiYCs1CeLwx6FBFFuwtMDuOV1H5TvB15Q5hXhXxTMYkf3qnEQ7PQgSCCehgMG6zSYnZZpdvb6qtTVJZQg3P1Q73mWOeHvr8oRkEgiUixhxExEhChyoy0/wmknZ7mcoSPLMOf27dZ14VUe6wkYQRm4eYTqShg8Hpo02SRFOzFFaW4JnCOtzjGXPKIX10x83S9c48RDJ1FzoYDNYfQ7ThGGJHm/H6iy/seNgd21tVWIf7zDFPD30l95K8xhMpiMzdHHSoIiTS2ITYEVv5IbzfDesOc8pBn3Rn6c9jZmYBIpe/Dx2qSKCuHsE3GhGqtyHSUDvcZ07mt4vk8mtlf3LOhFgrrEOH/N6/1ihRsr3CnHLQR2+B/uI6UvNpiI2Nh9DB4A+HDkvJRF0DJg4f2Tt1DTJPD30l97/yapppiEdbj1ELqsyzQg998r/5RyX3YnoRovwbVcNQYmX45f+v6l7H04Yfk8hmMjho+PEI9x9BHDSyyKlTn+MgGRwclkX+AwL0IWh9yoTTAAAAAElFTkSuQmCC" InformativeScreenshot="be746645938c9f472491a40236eac65b.jpg" Reference="1ko6nVJT7ESy3-uSXuZvmQ/Ry4cNN645E-JaaVAs7sN-Q" ScopeSelectorArgument="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*' /&gt;" SearchSteps="Image" TargetType="ImageBased" Version="V6" WaitForReadyArgument="Interactive">
                                                                  <uix:TargetAnchorable.PointOffset>
                                                                    <uix:PointOffset Position="TopRight" X="-15" Y="15" />
                                                                  </uix:TargetAnchorable.PointOffset>
                                                                </uix:TargetAnchorable>
                                                              </uix:NClick.Target>
                                                            </uix:NClick>
                                                          </TryCatch.Try>
                                                          <TryCatch.Catches>
                                                            <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_RecoveryHukukKapat">
                                                              <ActivityAction x:TypeArguments="s:Exception">
                                                                <ActivityAction.Argument>
                                                                  <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                                                </ActivityAction.Argument>
                                                                <ui:LogMessage DisplayName="Log - Hukuk recovery kapat hatasi" sap2010:WorkflowViewState.IdRef="LogMessage_RecoveryHukukKapatHata" Level="Warn" Message="[&quot;Hukuk arama recovery kapat tik hatasi: &quot; + exception.Message]" />
                                                              </ActivityAction>
                                                            </Catch>
                                                          </TryCatch.Catches>
                                                        </TryCatch>
                                                        <ui:UiElementExists DisplayName="Element Exists - is listesi (recovery sonrasi)" Exists="[bool_IsListesiGorunurSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiRecoverySonrasi">
                                                          <ui:UiElementExists.Target>
                                                            <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java role='table' /&gt;" TimeoutMS="15000" />
                                                          </ui:UiElementExists.Target>
                                                        </ui:UiElementExists>
                                                        <Assign DisplayName="Assign bool_HukukAcikSatirSonu (recovery sonrasi)" sap2010:WorkflowViewState.IdRef="Assign_HukukAcikRecoveryRecheck">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_HukukAcikSatirSonu]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <ui:UiElementExists DisplayName="Element Exists - Hukuk hala acik mi (recovery sonrasi)" Exists="[bool_HukukAcikSatirSonu]" sap2010:WorkflowViewState.IdRef="UiElementExists_HukukAcikRecoveryRecheck">
                                                          <ui:UiElementExists.Target>
                                                            <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;" TimeoutMS="3000" />
                                                          </ui:UiElementExists.Target>
                                                        </ui:UiElementExists>
                                                        <Assign DisplayName="Assign bool_RecoveryHukukOk" sap2010:WorkflowViewState.IdRef="Assign_RecoveryHukukOk">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_RecoveryHukukOk]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">[bool_IsListesiGorunurSatirSonu AndAlso Not bool_HukukAcikSatirSonu]</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
                                                        <If Condition="[bool_RecoveryHukukOk]" sap2010:WorkflowViewState.IdRef="If_RecoveryHukukOk">
                                                          <If.Then>
                                                            <ui:LogMessage DisplayName="Log - Hukuk recovery basarili" sap2010:WorkflowViewState.IdRef="LogMessage_RecoveryHukukOk" Level="Info" Message="[&quot;Hukuk arama recovery basarili, satir yeniden denenecek. Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya)]" />
                                                          </If.Then>
                                                          <If.Else>
                                                            <ui:LogMessage DisplayName="Log - Hukuk recovery basarisiz" sap2010:WorkflowViewState.IdRef="LogMessage_RecoveryHukukFail" Level="Error" Message="[&quot;Hukuk arama recovery basarisiz. Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya)]" />
                                                          </If.Else>
                                                        </If>
                                                      </Sequence>
                                                    </If.Then>
                                                    <If.Else>
                                                      <ui:LogMessage DisplayName="Log - Satir sonu ekran kirli (hukuk disi)" sap2010:WorkflowViewState.IdRef="LogMessage_EkranKirliHukukDisi" Level="Warn" Message="[&quot;Satir sonu ekran kirli (hukuk disi). Hukuk=&quot; + bool_HukukAcikSatirSonu.ToString + &quot; Aktarim=&quot; + bool_IsAktarimiAcikSatirSonu.ToString + &quot; Yonlendir=&quot; + bool_YonlendirAcikSatirSonu.ToString + &quot; Popup=&quot; + bool_PopupAcikSatirSonu.ToString + &quot; IsListesi=&quot; + bool_IsListesiGorunurSatirSonu.ToString]" />
                                                    </If.Else>
                                                  </If>
                                                  <Assign DisplayName="Assign int_SatirDenemeSayisi++ (retry)" sap2010:WorkflowViewState.IdRef="Assign_SatirDenemeArtir">
                                                    <Assign.To>
                                                      <OutArgument x:TypeArguments="x:Int32">[int_SatirDenemeSayisi]</OutArgument>
                                                    </Assign.To>
                                                    <Assign.Value>
                                                      <InArgument x:TypeArguments="x:Int32">[int_SatirDenemeSayisi + 1]</InArgument>
                                                    </Assign.Value>
                                                  </Assign>
                                                </If.Else>
                                              </If>
                                            </Sequence>
                            </Sequence>
                          </While.Body>
                        </While>
                        <If Condition="[Not bool_SatirTamamlandi]" sap2010:WorkflowViewState.IdRef="If_SatirTamamlanamadiKritik">
                          <If.Then>
                            <Sequence DisplayName="Satir kritik dur (Faz 3)" sap2010:WorkflowViewState.IdRef="Sequence_SatirKritikDur">
                              <ui:LogMessage DisplayName="Log - KRITIK satir toparlanamadi" sap2010:WorkflowViewState.IdRef="LogMessage_SatirKritikDur" Level="Error" Message="[&quot;KRITIK: Satir toparlanamadi, robot durduruluyor. Deneme=&quot; + int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString + &quot; Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya) + &quot; Aciklama=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarAciklama), &quot;(bos)&quot;, str_SatirAnahtarAciklama) + &quot; HukukAcik=&quot; + bool_HukukAcikSatirSonu.ToString]" />
                              <Assign DisplayName="Assign bool_RobotDevam=False (kritik)" sap2010:WorkflowViewState.IdRef="Assign_RobotDevamFalse">
                                <Assign.To>
                                  <OutArgument x:TypeArguments="x:Boolean">[bool_RobotDevam]</OutArgument>
                                </Assign.To>
                                <Assign.Value>
                                  <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                </Assign.Value>
                              </Assign>
                            </Sequence>
                          </If.Then>
                        </If>
                      </If.Then>
                      <If.Else>
                        <ui:LogMessage DisplayName="Log - Robot durdu, satir atlandi" sap2010:WorkflowViewState.IdRef="LogMessage_RobotDurduSatirAtla" Level="Error" Message="[&quot;Robot durduruldu (bool_RobotDevam=False); satir islenmedi. Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya)]" />
                      </If.Else>
                    </If>
                  </Sequence>
                </ActivityAction>"""

if "Sequence_SatirSonuEkranState" not in content:
    if anchor_end_satir_isle not in content:
        raise SystemExit("ERROR: anchor end If_SatirIslenecek not found")
    content = content.replace(anchor_end_satir_isle, satir_sonu_close, 1)

# Fix recovery recheck: remove bogus assign that sets hukuk to false before recheck
# The Assign_HukukAcikRecoveryRecheck setting False before UiElementExists is wrong - remove that assign block
bad_assign = """                                                        <Assign DisplayName="Assign bool_HukukAcikSatirSonu (recovery sonrasi)" sap2010:WorkflowViewState.IdRef="Assign_HukukAcikRecoveryRecheck">
                                                          <Assign.To>
                                                            <OutArgument x:TypeArguments="x:Boolean">[bool_HukukAcikSatirSonu]</OutArgument>
                                                          </Assign.To>
                                                          <Assign.Value>
                                                            <InArgument x:TypeArguments="x:Boolean">False</InArgument>
                                                          </Assign.Value>
                                                        </Assign>
"""
content = content.replace(bad_assign, "")

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

# Validate
ET.parse(path)
ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', content)
from collections import Counter
c = Counter(ids)
dups = {k: v for k, v in c.items() if v > 1}
print("XML well-formed: OK")
print(f"IdRef count: {len(ids)} unique: {len(set(ids))}")
if dups:
    print("DUPLICATES:", dups)
    raise SystemExit(1)
print("Duplicate IdRefs: none")
print("Done.")
