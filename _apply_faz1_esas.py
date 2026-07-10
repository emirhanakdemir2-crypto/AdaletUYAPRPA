# -*- coding: utf-8 -*-
"""Faz 1: Hukuk arama sonrasi esas no dogrulama + bool_EsasNoGuvenli kill switch."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter

MAIN = Path(__file__).resolve().parent / "Main.xaml"


def esas_block(suffix: str, guid_suffix: str) -> str:
    indent = "                                "
    i2 = indent + "  "
    return f'''{indent}<Assign DisplayName="Assign bool_EsasNoGuvenli=False ({suffix})" sap2010:WorkflowViewState.IdRef="Assign_EsasNoGuvenliReset{suffix}">
{i2}<Assign.To>
{i2}  <OutArgument x:TypeArguments="x:Boolean">[bool_EsasNoGuvenli]</OutArgument>
{i2}</Assign.To>
{i2}<Assign.Value>
{i2}  <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
{i2}</Assign.Value>
{indent}</Assign>
{indent}<If Condition="[bool_DosyaNoGecerli AndAlso Not String.IsNullOrWhiteSpace(str_DosyaYil) AndAlso Not String.IsNullOrWhiteSpace(str_DosyaSira)]" sap2010:WorkflowViewState.IdRef="If_EsasNoDogrulama{suffix}">
{i2}<If.Then>
{i2}  <Sequence DisplayName="Esas no dogrulama ({suffix})" sap2010:WorkflowViewState.IdRef="Sequence_EsasNoDogrulama{suffix}">
{i2}    <Assign DisplayName="Assign str_BeklenenEsasNo ({suffix})" sap2010:WorkflowViewState.IdRef="Assign_BeklenenEsasNo{suffix}">
{i2}      <Assign.To>
{i2}        <OutArgument x:TypeArguments="x:String">[str_BeklenenEsasNo]</OutArgument>
{i2}      </Assign.To>
{i2}      <Assign.Value>
{i2}        <InArgument x:TypeArguments="x:String">[If(System.Text.RegularExpressions.Regex.IsMatch(If(String.IsNullOrWhiteSpace(str_DosyaNo), String.Empty, str_DosyaNo.Trim()), &quot;^\\d{{4}}/\\d+$&quot;), System.Text.RegularExpressions.Regex.Match(str_DosyaNo.Trim(), &quot;\\d{{4}}/\\d+&quot;).Value, str_DosyaYil.Trim() + &quot;/&quot; + str_DosyaSira.Trim())]</InArgument>
{i2}      </Assign.Value>
{i2}    </Assign>
{i2}    <ui:UiElementExists DisplayName="Element Exists - Hukuk arama sonuc satiri ({suffix})" sap2010:WorkflowViewState.IdRef="UiElementExists_HukukSonucSatir{suffix}" Exists="[bool_HukukSonucSatirMevcut]">
{i2}      <ui:UiElementExists.Target>
{i2}        <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;&lt;java cls='UyapJTable' role='table' /&gt;&lt;java role='label' tableCol='0' tableRow='0' /&gt;" TimeoutMS="15000" />
{i2}      </ui:UiElementExists.Target>
{i2}    </ui:UiElementExists>
{i2}    <If Condition="[bool_HukukSonucSatirMevcut]" sap2010:WorkflowViewState.IdRef="If_HukukSonucSatirMevcut{suffix}">
{i2}      <If.Then>
{i2}        <Sequence DisplayName="Hukuk sonuc esas no oku ({suffix})" sap2010:WorkflowViewState.IdRef="Sequence_HukukSonucEsasOku{suffix}">
{i2}          <TryCatch DisplayName="Esas no NGetText ({suffix})" sap2010:WorkflowViewState.IdRef="TryCatch_HukukEsasOku{suffix}">
{i2}            <TryCatch.Try>
{i2}              <uix:NGetText DisplayName="Get Text esas no (Hukuk arama sonucu) ({suffix})" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NGetText_HukukUiEsasNo{suffix}" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[str_HukukUiEsasNo]" Version="V5">
{i2}                <uix:NGetText.Target>
{i2}                  <uix:TargetAnchorable ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java name='Dosya Arama Ekranı' role='internal frame' /&gt;&lt;java cls='UyapJTable' role='table' /&gt;&lt;java role='label' tableCol='0' tableRow='0' /&gt;" Guid="f1a2b3c4-d5e6-7890-abcd-ef123456f1{guid_suffix}" ScopeSelectorArgument="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*' /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
{i2}                </uix:NGetText.Target>
{i2}              </uix:NGetText>
{i2}            </TryCatch.Try>
{i2}            <TryCatch.Catches>
{i2}              <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_HukukEsasOku{suffix}">
{i2}                <ActivityAction x:TypeArguments="s:Exception">
{i2}                  <ActivityAction.Argument>
{i2}                    <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
{i2}                  </ActivityAction.Argument>
{i2}                  <Assign DisplayName="Assign str_HukukUiEsasNo bos (hata) ({suffix})" sap2010:WorkflowViewState.IdRef="Assign_HukukUiEsasNoBos{suffix}">
{i2}                    <Assign.To>
{i2}                      <OutArgument x:TypeArguments="x:String">[str_HukukUiEsasNo]</OutArgument>
{i2}                    </Assign.To>
{i2}                    <Assign.Value>
{i2}                      <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
{i2}                    </Assign.Value>
{i2}                  </Assign>
{i2}                </ActivityAction>
{i2}              </Catch>
{i2}            </TryCatch.Catches>
{i2}          </TryCatch>
{i2}          <Assign DisplayName="Assign bool_EsasNoGuvenli (karsilastir) ({suffix})" sap2010:WorkflowViewState.IdRef="Assign_EsasNoGuvenliKarsilastir{suffix}">
{i2}            <Assign.To>
{i2}              <OutArgument x:TypeArguments="x:Boolean">[bool_EsasNoGuvenli]</OutArgument>
{i2}            </Assign.To>
{i2}            <Assign.Value>
{i2}              <InArgument x:TypeArguments="x:Boolean">[Not String.IsNullOrEmpty(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), String.Empty, str_BeklenenEsasNo.Trim().Replace(&quot; &quot;, String.Empty)), &quot;\\d{{4}}/\\d+&quot;).Value) AndAlso System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), String.Empty, str_BeklenenEsasNo.Trim().Replace(&quot; &quot;, String.Empty)), &quot;\\d{{4}}/\\d+&quot;).Value.Equals(System.Text.RegularExpressions.Regex.Match(If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), String.Empty, str_HukukUiEsasNo.Trim().Replace(&quot; &quot;, String.Empty)), &quot;\\d{{4}}/\\d+&quot;).Value, StringComparison.Ordinal)]</InArgument>
{i2}            </Assign.Value>
{i2}          </Assign>
{i2}          <If Condition="[bool_EsasNoGuvenli]" sap2010:WorkflowViewState.IdRef="If_EsasNoEslesti{suffix}">
{i2}            <If.Then>
{i2}              <ui:LogMessage DisplayName="Log - Esas no dogrulandi ({suffix})" sap2010:WorkflowViewState.IdRef="LogMessage_EsasNoOk{suffix}" Level="Info" Message="[&quot;Hukuk arama sonrasi esas no dogrulandi ({suffix}). beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo)]" />
{i2}            </If.Then>
{i2}            <If.Else>
{i2}              <Sequence DisplayName="Esas no uyusmazligi ({suffix})" sap2010:WorkflowViewState.IdRef="Sequence_EsasNoUyusmaz{suffix}">
{i2}                <ui:LogMessage DisplayName="Log - Esas no uyusmazligi ({suffix})" sap2010:WorkflowViewState.IdRef="LogMessage_EsasNoUyusmaz{suffix}" Level="Warn" Message="[&quot;Hukuk arama sonrasi esas no uyusmazligi ({suffix}); satir guvenli atlanacak. beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo) + &quot; str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
{i2}                <Assign DisplayName="Assign bool_SatirIslenebilir=False (esas no) ({suffix})" sap2010:WorkflowViewState.IdRef="Assign_SatirIslenebilirEsasNo{suffix}">
{i2}                  <Assign.To>
{i2}                    <OutArgument x:TypeArguments="x:Boolean">[bool_SatirIslenebilir]</OutArgument>
{i2}                  </Assign.To>
{i2}                  <Assign.Value>
{i2}                    <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
{i2}                  </Assign.Value>
{i2}                </Assign>
{i2}              </Sequence>
{i2}            </If.Else>
{i2}          </If>
{i2}        </Sequence>
{i2}      </If.Then>
{i2}      <If.Else>
{i2}        <Sequence DisplayName="Hukuk sonuc satiri yok ({suffix})" sap2010:WorkflowViewState.IdRef="Sequence_HukukSonucYok{suffix}">
{i2}          <ui:LogMessage DisplayName="Log - Hukuk arama sonucu gorunmedi ({suffix})" sap2010:WorkflowViewState.IdRef="LogMessage_HukukSonucYok{suffix}" Level="Warn" Message="[&quot;Hukuk arama sonrasi sonuc satiri gorunmedi ({suffix}); satir guvenli atlanacak. beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />
{i2}          <Assign DisplayName="Assign bool_SatirIslenebilir=False (sonuc yok) ({suffix})" sap2010:WorkflowViewState.IdRef="Assign_SatirIslenebilirSonucYok{suffix}">
{i2}            <Assign.To>
{i2}              <OutArgument x:TypeArguments="x:Boolean">[bool_SatirIslenebilir]</OutArgument>
{i2}            </Assign.To>
{i2}            <Assign.Value>
{i2}              <InArgument x:TypeArguments="x:Boolean">[False]</InArgument>
{i2}            </Assign.Value>
{i2}          </Assign>
{i2}        </Sequence>
{i2}      </If.Else>
{i2}    </If>
{i2}  </Sequence>
{i2}</If.Then>
{indent}</If>
'''


def main():
    text = MAIN.read_text(encoding="utf-8")

    if "bool_EsasNoGuvenli" not in text:
        text = text.replace(
            '                      <Variable x:TypeArguments="x:String" Name="str_ManuelGirilen" />\n                    </Sequence.Variables>',
            '                      <Variable x:TypeArguments="x:String" Name="str_ManuelGirilen" />\n'
            '                      <Variable x:TypeArguments="x:Boolean" Name="bool_EsasNoGuvenli" />\n'
            '                      <Variable x:TypeArguments="x:String" Name="str_HukukUiEsasNo" />\n'
            '                      <Variable x:TypeArguments="x:String" Name="str_BeklenenEsasNo" />\n'
            '                      <Variable x:TypeArguments="x:Boolean" Name="bool_HukukSonucSatirMevcut" />\n'
            '                    </Sequence.Variables>',
        )

    if "If_EsasNoDogrulamaDirect" not in text:
        anchor_direct = (
            '                                    <ui:LogMessage DisplayName="Log - Hukuk arama atlandı (doğrudan)" '
            'sap:VirtualizedContainerService.HintSize="450,143" sap2010:WorkflowViewState.IdRef="LogMessage_HukukAtlandiDirect" '
            'Level="Info" Message="[&quot;Geçersiz dosya no nedeniyle hukuk arama atlandı: &quot; + str_DosyaNo]" />\n'
            '                                  </If.Else>\n'
            '                                </If>\n'
            '                              </Sequence>'
        )
        if anchor_direct not in text:
            raise SystemExit("Direct anchor not found")
        text = text.replace(
            anchor_direct,
            anchor_direct.replace(
                '                                </If>\n                              </Sequence>',
                '                                </If>\n' + esas_block("Direct", "01") + '                              </Sequence>',
            ),
        )

    if "If_EsasNoDogrulamaOcr" not in text:
        anchor_ocr = (
            '                                          <ui:LogMessage DisplayName="Log - Hukuk arama atlandı (OCR)" '
            'sap:VirtualizedContainerService.HintSize="450,143" sap2010:WorkflowViewState.IdRef="LogMessage_HukukAtlandiOcr" '
            'Level="Info" Message="[&quot;Geçersiz dosya no nedeniyle hukuk arama atlandı: &quot; + str_DosyaNo]" />\n'
            '                                        </If.Else>\n'
            '                                      </If>\n'
            '                                    </Sequence>'
        )
        if anchor_ocr not in text:
            raise SystemExit("OCR anchor not found")
        text = text.replace(
            anchor_ocr,
            anchor_ocr.replace(
                '                                      </If>\n                                    </Sequence>',
                '                                      </If>\n' + esas_block("Ocr", "02") + '                                    </Sequence>',
            ),
        )

    if "If_EsasNoDogrulamaPT" not in text:
        anchor_pt = (
            '                                    <ui:LogMessage DisplayName="Log - PT hukuk arama atlandi" '
            'sap:VirtualizedContainerService.HintSize="450,143" sap2010:WorkflowViewState.IdRef="LogMessage_PTHukukAtlandi" '
            'Level="Info" Message="[&quot;Para/tahsilat: gecersiz dosya no, hukuk arama atlandi: &quot; + str_DosyaNo]" />\n'
            '                                  </If.Else>\n'
            '                                </If>\n'
            '                                <uix:NGetText DisplayName="Get Text Hakim (para/tahsilat)"'
        )
        if anchor_pt not in text:
            raise SystemExit("PT anchor not found")
        text = text.replace(
            anchor_pt,
            anchor_pt.replace(
                '                                </If>\n                                <uix:NGetText DisplayName="Get Text Hakim (para/tahsilat)"',
                '                                </If>\n' + esas_block("PT", "03") + '                                <uix:NGetText DisplayName="Get Text Hakim (para/tahsilat)"',
            ),
        )

    text = text.replace(
        '<If Condition="[bool_SatirIslenebilir]" sap:VirtualizedContainerService.HintSize="524,2833" sap2010:WorkflowViewState.IdRef="If_EvrakYonlendir">',
        '<If Condition="[bool_SatirIslenebilir AndAlso bool_EsasNoGuvenli]" sap:VirtualizedContainerService.HintSize="524,2833" sap2010:WorkflowViewState.IdRef="If_EvrakYonlendir">',
    )

    if "If_PTEsasNoGuvenli" not in text:
        pt_start = '                                <uix:NGetText DisplayName="Get Text Hakim (para/tahsilat)"'
        pt_end = (
            '                                    </Sequence>\n'
            '                                  </If.Then>\n'
            '                                  <If.Else>\n'
            '                                    <ui:LogMessage DisplayName="Log - PT satir gorunur degil"'
        )
        s = text.find(pt_start)
        e = text.find(pt_end)
        if s == -1 or e == -1 or e <= s:
            raise SystemExit(f"PT wrap markers not found (s={s}, e={e})")
        block = text[s:e]
        extra_indent = "      "
        indented = "\n".join(
            (extra_indent + line) if line.strip() else line
            for line in block.splitlines()
        )
        wrapped = (
            '                                <If Condition="[bool_EsasNoGuvenli]" sap2010:WorkflowViewState.IdRef="If_PTEsasNoGuvenli">\n'
            '                                  <If.Then>\n'
            '                                    <Sequence DisplayName="Para/tahsilat - esas no guvenli" sap2010:WorkflowViewState.IdRef="Sequence_PTEsasNoGuvenliThen">\n'
            + indented + "\n"
            '                                    </Sequence>\n'
            '                                  </If.Then>\n'
            '                                  <If.Else>\n'
            '                                    <ui:LogMessage DisplayName="Log - PT esas no guvenli degil" sap2010:WorkflowViewState.IdRef="LogMessage_PTEsasNoGuvenliDegil" Level="Warn" Message="[&quot;Para/tahsilat: esas no dogrulanamadi veya uyusmadi; aktarim/yonlendirme atlandi. beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_BeklenenEsasNo), &quot;(bos)&quot;, str_BeklenenEsasNo) + &quot; ui=&quot; + If(String.IsNullOrWhiteSpace(str_HukukUiEsasNo), &quot;(bos)&quot;, str_HukukUiEsasNo) + &quot; str_DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo)]" />\n'
            '                                  </If.Else>\n'
            '                                </If>\n'
        )
        text = text[:s] + wrapped + text[e:]

    MAIN.write_text(text, encoding="utf-8")
    print("Main.xaml updated.")

    try:
        ET.parse(MAIN)
        print("XML well-formed: OK")
    except ET.ParseError as ex:
        print(f"XML well-formed: FAIL - {ex}")

    ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', text)
    dupes = [k for k, v in Counter(ids).items() if v > 1]
    if dupes:
        print(f"Duplicate IdRef: FAIL ({len(dupes)} duplicates)")
        for d in dupes[:20]:
            print(f"  - {d} ({Counter(ids)[d]}x)")
    else:
        print(f"Duplicate IdRef: OK ({len(ids)} unique IdRefs)")


if __name__ == "__main__":
    main()
