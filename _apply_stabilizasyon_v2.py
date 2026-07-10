"""Apply Stabilizasyon Faz 2-7 via exact string replacements."""
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "Main.xaml"
BIZ = ROOT / "Business_HakimdenKisiye.xaml"

NORM = (
    'If(String.IsNullOrEmpty({v}), String.Empty, '
    '{v}.Trim().ToLower(System.Globalization.CultureInfo.GetCultureInfo("tr-TR"))'
    '.Replace("ı","i").Replace("ş","s").Replace("ğ","g").Replace("ü","u").Replace("ö","o").Replace("ç","c"))'
)


def replace_once(text, old, new, label):
    if old not in text:
        if new in text:
            print(f"SKIP: {label}")
            return text
        raise RuntimeError(f"Anchor not found: {label}")
    if new in text:
        print(f"SKIP: {label}")
        return text
    print(f"APPLY: {label}")
    return text.replace(old, new, 1)


def row_block(prefix, table_row, expected_dosya, allow_empty=False):
    ui_d, ui_a, ui_n = f"str_{prefix}UiDosya", f"str_{prefix}UiAciklama", f"str_{prefix}UiAciklamaNorm"
    b = f"bool_{prefix}SatirEslesme"
    if allow_empty:
        dm = (
            f"(String.IsNullOrWhiteSpace({expected_dosya}) OrElse String.Equals("
            f"If(String.IsNullOrWhiteSpace({ui_d}), String.Empty, {ui_d}.Trim), "
            f"If(String.IsNullOrWhiteSpace({expected_dosya}), String.Empty, {expected_dosya}.Trim), "
            f"StringComparison.OrdinalIgnoreCase))"
        )
    else:
        dm = (
            f"String.Equals(If(String.IsNullOrWhiteSpace({expected_dosya}), String.Empty, {expected_dosya}.Trim), "
            f"If(String.IsNullOrWhiteSpace({ui_d}), String.Empty, {ui_d}.Trim), StringComparison.OrdinalIgnoreCase)"
        )
    match = (
        f"{dm} AndAlso String.Equals(If(String.IsNullOrEmpty(str_AciklamaNorm), String.Empty, str_AciklamaNorm), "
        f"If(String.IsNullOrEmpty({ui_n}), String.Empty, {ui_n}), StringComparison.Ordinal)"
    )
    return f'''                                <ui:LogMessage DisplayName="Log - {prefix} satir teshis baslangic" sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}SatirTeshisBasla" Level="Info" Message="[&quot;{prefix} satir teshis baslangic. SatirSirasi=&quot; + SatirSirasi.ToString + &quot; tableRow=&quot; + {table_row}.ToString + &quot; beklenen Dosya=&quot; + If(String.IsNullOrWhiteSpace({expected_dosya}), &quot;(bos)&quot;, {expected_dosya}) + &quot; AciklamaNorm=&quot; + If(String.IsNullOrEmpty(str_AciklamaNorm), &quot;(bos)&quot;, str_AciklamaNorm) + &quot;&quot;]" />
                                <TryCatch DisplayName="{prefix} UI satir okuma" sap2010:WorkflowViewState.IdRef="TryCatch_{prefix}UiOku">
                                  <TryCatch.Try>
                                    <Sequence sap2010:WorkflowViewState.IdRef="Sequence_{prefix}UiOkuTry">
                                      <uix:NGetText DisplayName="Get Text Dosya ({prefix})" sap2010:WorkflowViewState.IdRef="NGetText_{prefix}Dosya" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[{ui_d}]" Version="V5">
                                        <uix:NGetText.Target>
                                          <uix:TargetAnchorable ElementType="Text" FullSelectorArgument="[string.Format(&quot;&lt;java name=&apos;İş Listesi (GNL_IS_001)&apos; role=&apos;internal frame&apos; /&gt;&lt;java role=&apos;table&apos; /&gt;&lt;java role=&apos;label&apos; tableCol=&apos;7&apos; tableRow=&apos;{{0}}&apos; /&gt;&quot;, {table_row})]" ScopeSelectorArgument="&lt;wnd app=&apos;jp2launcher.exe&apos; cls=&apos;SunAwtFrame&apos; title=&apos;UYAP - [MHKKATIP]*&apos; /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                        </uix:NGetText.Target>
                                      </uix:NGetText>
                                      <uix:NGetText DisplayName="Get Text Aciklama ({prefix})" sap2010:WorkflowViewState.IdRef="NGetText_{prefix}Aciklama" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[{ui_a}]" Version="V5">
                                        <uix:NGetText.Target>
                                          <uix:TargetAnchorable ElementType="Text" FullSelectorArgument="[string.Format(&quot;&lt;java name=&apos;İş Listesi (GNL_IS_001)&apos; role=&apos;internal frame&apos; /&gt;&lt;java role=&apos;table&apos; /&gt;&lt;java role=&apos;label&apos; tableCol=&apos;13&apos; tableRow=&apos;{{0}}&apos; /&gt;&quot;, {table_row})]" ScopeSelectorArgument="&lt;wnd app=&apos;jp2launcher.exe&apos; cls=&apos;SunAwtFrame&apos; title=&apos;UYAP - [MHKKATIP]*&apos; /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                        </uix:NGetText.Target>
                                      </uix:NGetText>
                                      <Assign sap2010:WorkflowViewState.IdRef="Assign_{prefix}UiAciklamaNorm">
                                        <Assign.To><OutArgument x:TypeArguments="x:String">[{ui_n}]</OutArgument></Assign.To>
                                        <Assign.Value><InArgument x:TypeArguments="x:String">[{NORM.format(v=ui_a)}]</InArgument></Assign.Value>
                                      </Assign>
                                      <Assign sap2010:WorkflowViewState.IdRef="Assign_{prefix}SatirEslesme">
                                        <Assign.To><OutArgument x:TypeArguments="x:Boolean">[{b}]</OutArgument></Assign.To>
                                        <Assign.Value><InArgument x:TypeArguments="x:Boolean">[{match}]</InArgument></Assign.Value>
                                      </Assign>
                                    </Sequence>
                                  </TryCatch.Try>
                                  <TryCatch.Catches>
                                    <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_{prefix}UiOku">
                                      <ActivityAction x:TypeArguments="s:Exception">
                                        <ActivityAction.Argument><DelegateInArgument x:TypeArguments="s:Exception" Name="exception" /></ActivityAction.Argument>
                                        <Sequence sap2010:WorkflowViewState.IdRef="Sequence_{prefix}UiOkuCatch">
                                          <Assign sap2010:WorkflowViewState.IdRef="Assign_{prefix}SatirEslesmeFail">
                                            <Assign.To><OutArgument x:TypeArguments="x:Boolean">[{b}]</OutArgument></Assign.To>
                                            <Assign.Value><InArgument x:TypeArguments="x:Boolean">[False]</InArgument></Assign.Value>
                                          </Assign>
                                          <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}UiOkuHata" Level="Warn" Message="[&quot;{prefix} UI satir okunamadi. Hata=&quot; + exception.Message + &quot;&quot;]" />
                                        </Sequence>
                                      </ActivityAction>
                                    </Catch>
                                  </TryCatch.Catches>
                                </TryCatch>
                                <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}SatirEslesmeSonuc" Level="Info" Message="[&quot;{prefix} eslesme=&quot; + {b}.ToString + &quot; UI Dosya=&quot; + If(String.IsNullOrWhiteSpace({ui_d}), &quot;(bos)&quot;, {ui_d}) + &quot;&quot;]" />
                                <If Condition="[{b}]" sap2010:WorkflowViewState.IdRef="If_{prefix}SatirEslesme">
                                  <If.Then>
                                    <Sequence DisplayName="{prefix} satir eslesti" sap2010:WorkflowViewState.IdRef="Sequence_{prefix}SatirEslesmeThen">
'''


def close_if(prefix, msg):
    return f'''                                    </Sequence>
                                  </If.Then>
                                  <If.Else>
                                    <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}SatirEslesmedi" Level="Warn" Message="[{msg}]" />
                                  </If.Else>
                                </If>
'''


def apply_main():
    t = MAIN.read_text(encoding="utf-8")
    t = replace_once(
        t,
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_PTSatirEslesme" />\n                      <Variable x:TypeArguments="x:Boolean" Name="bool_SatirGorunur" />',
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_PTSatirEslesme" />\n'
        '                      <Variable x:TypeArguments="x:String" Name="str_EvrakUiDosya" />\n'
        '                      <Variable x:TypeArguments="x:String" Name="str_EvrakUiAciklama" />\n'
        '                      <Variable x:TypeArguments="x:String" Name="str_EvrakUiAciklamaNorm" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_EvrakSatirEslesme" />\n'
        '                      <Variable x:TypeArguments="x:String" Name="str_OcrUiDosya" />\n'
        '                      <Variable x:TypeArguments="x:String" Name="str_OcrUiAciklama" />\n'
        '                      <Variable x:TypeArguments="x:String" Name="str_OcrUiAciklamaNorm" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_OcrSatirEslesme" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_NotEkleHazir" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_PopupEvetGorunur" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_PopupTamamGorunur" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_IsListesiDonusOk" />\n'
        '                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTAktarDeneme" />\n'
        '                      <Variable x:TypeArguments="x:Int32" Default="2" Name="int_PTAktarMaxDeneme" />\n'
        '                      <Variable x:TypeArguments="x:Boolean" Name="bool_SatirGorunur" />',
        "variables",
    )

    # Faz 2 Evrak
    evrak_open = row_block("Evrak", "SatirSirasi", "If(String.IsNullOrWhiteSpace(str_DosyaNo), str_SatirAnahtarDosya, str_DosyaNo)")
    t = replace_once(
        t,
        '                                      <uix:NClick ActivateBefore="True" ClickType="[UiPath.UIAutomationNext.Enums.NClickType.Double]" DisplayName="Click \'{{TiklanacakDosya}}\'" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="488,57" sap2010:WorkflowViewState.IdRef="NClick_12"',
        evrak_open + '                                      <uix:NClick ActivateBefore="True" ClickType="[UiPath.UIAutomationNext.Enums.NClickType.Double]" DisplayName="Click \'{{TiklanacakDosya}}\'" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="488,57" sap2010:WorkflowViewState.IdRef="NClick_12"',
        "faz2 evrak open",
    )
    evrak_close = close_if(
        "Evrak",
        '&quot;Evrak satir Dosya/Aciklama eslesmedi; yonlendirme atlandi. SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;',
    )
    t = replace_once(
        t,
        '                                          </Sequence>\n                                        </If.Then>\n                                      </If>\n                                    </Sequence>\n                                  </If.Then>\n                                  <If.Else>\n                                <ui:LogMessage DisplayName="PERF - Yonlendirme"',
        '                                          </Sequence>\n                                        </If.Then>\n                                      </If>\n' + evrak_close + '                                    </Sequence>\n                                  </If.Then>\n                                  <If.Else>\n                                <ui:LogMessage DisplayName="PERF - Yonlendirme"',
        "faz2 evrak close",
    )

    # Faz 3 OCR
    ocr_open = row_block("Ocr", "SatirSirasi", "str_SatirAnahtarDosya", allow_empty=True)
    t = replace_once(
        t,
        '                                      <uix:NClick ActivateBefore="True" ClickType="[UiPath.UIAutomationNext.Enums.NClickType.Double]" DisplayName="Click \'label\'" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="452,194" sap2010:WorkflowViewState.IdRef="NClick_32"',
        ocr_open + '                                      <uix:NClick ActivateBefore="True" ClickType="[UiPath.UIAutomationNext.Enums.NClickType.Double]" DisplayName="Click \'label\'" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="452,194" sap2010:WorkflowViewState.IdRef="NClick_32"',
        "faz3 ocr open",
    )
    ocr_close = close_if(
        "Ocr",
        '&quot;OCR satir eslesmedi; evrak acma atlandi. SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;',
    )
    t = replace_once(
        t,
        '                                    </Sequence>\n                                  </If.Then>\n                                  <If.Else>\n                                    <ui:LogMessage DisplayName="Log - OCR satir gorunur degil"',
        ocr_close + '                                    </Sequence>\n                                  </If.Then>\n                                  <If.Else>\n                                    <ui:LogMessage DisplayName="Log - OCR satir gorunur degil"',
        "faz3 ocr close",
    )

    # Faz 4 Not Ekle
    not_block = '''                                <ui:UiElementExists DisplayName="Element Exists - Not checkbox hazir" Exists="[bool_NotEkleHazir]" sap2010:WorkflowViewState.IdRef="UiElementExists_NotEkleHazir">
                                  <ui:UiElementExists.Target>
                                    <ui:Target Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='Birim Gelen Evrak Kayıt İşlemleri (EVR_GNL_004)' role='internal frame' /&gt;&lt;java hasTableAncestor='0' role='page tab list' /&gt;&lt;java name='Notlar (1)' role='page tab' /&gt;&lt;java name=' İlgisi nedeniyle gönderilmiştir.' role='check box' checked='true' /&gt;" TimeoutMS="15000" />
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <If Condition="[bool_NotEkleHazir]" sap2010:WorkflowViewState.IdRef="If_NotEkleHazir">
                                  <If.Then>
                                    <Sequence sap2010:WorkflowViewState.IdRef="Sequence_NotEkleHazirThen">
'''
    not_close = '''                                    </Sequence>
                                  </If.Then>
                                  <If.Else>
                                    <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_NotEkleHazirDegil" Level="Warn" Message="[&quot;Not Ekle hazir degil; Isi Yonlendir atlandi. SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;]" />
                                  </If.Else>
                                </If>
'''
    t = replace_once(
        t,
        '                                      <Delay Duration="00:00:01" sap:VirtualizedContainerService.HintSize="488,57" sap2010:WorkflowViewState.IdRef="Delay_3">',
        not_block + '                                      <Delay Duration="00:00:01" sap:VirtualizedContainerService.HintSize="488,57" sap2010:WorkflowViewState.IdRef="Delay_3">',
        "faz4 not open",
    )
    t = replace_once(
        t,
        '                                      <If Condition="[Not String.IsNullOrWhiteSpace(str_HedefKisi)]" sap:VirtualizedContainerService.HintSize="488,442" sap2010:WorkflowViewState.IdRef="If_KisiSecimi">',
        not_close + '                                      <If Condition="[Not String.IsNullOrWhiteSpace(str_HedefKisi)]" sap:VirtualizedContainerService.HintSize="488,442" sap2010:WorkflowViewState.IdRef="If_KisiSecimi">',
        "faz4 not close",
    )

    popup_evet = "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='Dikkat!' role='internal frame' /&gt;&lt;java name='Evet' role='push button' /&gt;"
    popup_tamam = "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Aktarma İşlemi' role='internal frame' /&gt;&lt;java name='Tamam  ' role='push button' /&gt;"
    is_listesi = "[string.Format(&quot;&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java role='table' /&gt;&lt;java role='label' tableRow='{0}' /&gt;&quot;, SatirSirasi)]"

    def popup_wrap(click_anchor, bool_var, exists_id, selector, log_id, msg):
        pre = f'''                                <Assign sap2010:WorkflowViewState.IdRef="Assign_{exists_id}Reset">
                                  <Assign.To><OutArgument x:TypeArguments="x:Boolean">[{bool_var}]</OutArgument></Assign.To>
                                  <Assign.Value><InArgument x:TypeArguments="x:Boolean">[False]</InArgument></Assign.Value>
                                </Assign>
                                <ui:UiElementExists Exists="[{bool_var}]" sap2010:WorkflowViewState.IdRef="{exists_id}">
                                  <ui:UiElementExists.Target>
                                    <ui:Target Selector="{selector}" TimeoutMS="15000" />
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <If Condition="[{bool_var}]" sap2010:WorkflowViewState.IdRef="If_{exists_id}">
                                  <If.Then>
'''
        post = f'''                                  </If.Then>
                                  <If.Else>
                                    <ui:LogMessage sap2010:WorkflowViewState.IdRef="{log_id}" Level="Warn" Message="[{msg}]" />
                                  </If.Else>
                                </If>
'''
        return pre, post

    for anchor, bool_v, eid, sel, lid, msg in [
        (
            '                                      <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="Click \'Evet\'" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="452,57" sap2010:WorkflowViewState.IdRef="NClick_39"',
            "bool_PopupEvetGorunur",
            "UiElementExists_PopupEvetOcr",
            popup_evet,
            "LogMessage_PopupEvetOcrYok",
            '&quot;OCR Evet popup yok; tik atlandi.&quot; + &quot;&quot;',
        ),
        (
            '                                            <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="Click \'Evet\'" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="416,48" sap2010:WorkflowViewState.IdRef="NClick_21"',
            "bool_PopupEvetGorunur",
            "UiElementExists_PopupEvetEvrak",
            popup_evet,
            "LogMessage_PopupEvetEvrakYok",
            '&quot;Evrak Evet popup yok; tik atlandi.&quot; + &quot;&quot;',
        ),
        (
            '                                                  <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="[INDICATE] Evet butonu (para/tahsilat)" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="418,194" sap2010:WorkflowViewState.IdRef="NClick_PTEvet"',
            "bool_PopupEvetGorunur",
            "UiElementExists_PopupEvetPT",
            popup_evet,
            "LogMessage_PopupEvetPTYok",
            '&quot;PT Evet popup yok; tik atlandi.&quot; + &quot;&quot;',
        ),
        (
            '                                                                  <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="[INDICATE] Tamam butonu (para/tahsilat)" HealingAgentBehavior="SameAsCard" sap:VirtualizedContainerService.HintSize="418,185" sap2010:WorkflowViewState.IdRef="NClick_PTTamam"',
            "bool_PopupTamamGorunur",
            "UiElementExists_PopupTamamPT",
            popup_tamam,
            "LogMessage_PopupTamamPTYok",
            '&quot;PT Tamam popup yok; tik atlandi.&quot; + &quot;&quot;',
        ),
    ]:
        pre, post = popup_wrap(anchor, bool_v, eid, sel, lid, msg)
        t = replace_once(t, anchor, pre + anchor, f"faz5 pre {eid}")
        # close after NClick - find closing tag after anchor
        idx = t.find(anchor)
        end = t.find("</uix:NClick>", idx) + len("</uix:NClick>")
        if post.strip() not in t:
            print(f"APPLY: faz5 post {eid}")
            t = t[:end] + post + t[end:]

    donus = f'''                                <ui:UiElementExists Exists="[bool_IsListesiDonusOk]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiDonus">
                                  <ui:UiElementExists.Target><ui:Target Selector="{is_listesi}" TimeoutMS="15000" /></ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_IsListesiDonus" Level="Info" Message="[&quot;Is listesi donus kontrolu. gorunur=&quot; + bool_IsListesiDonusOk.ToString + &quot;&quot;]" />
'''
    donus_pt = donus.replace("UiElementExists_IsListesiDonus", "UiElementExists_IsListesiDonusPT").replace(
        "LogMessage_IsListesiDonus", "LogMessage_IsListesiDonusPT"
    ).replace("Is listesi donus kontrolu.", "Is listesi donus kontrolu (PT).")
    t = replace_once(
        t,
        '                                </uix:NClick>\n                                <Assign DisplayName="Assign dt_EvrakAcmaBaslangic',
        '                                </uix:NClick>' + donus + '\n                                <Assign DisplayName="Assign dt_EvrakAcmaBaslangic',
        "faz5 donus after NClick_4",
    )
    t = replace_once(
        t,
        '                                            </uix:NClick>\n                                            <If Condition="[Not String.IsNullOrWhiteSpace(DosyaDurumu)]" sap:VirtualizedContainerService.HintSize="454,453" sap2010:WorkflowViewState.IdRef="If_PTDosyaDurumu">',
        '                                            </uix:NClick>' + donus_pt + '\n                                            <If Condition="[Not String.IsNullOrWhiteSpace(DosyaDurumu)]" sap:VirtualizedContainerService.HintSize="454,453" sap2010:WorkflowViewState.IdRef="If_PTDosyaDurumu">',
        "faz5 donus after NClick_PTKapat",
    )

    t = replace_once(
        t,
        '                                                                  <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="[INDICATE] Aktar butonu (para/tahsilat)"',
        '                                                                  <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_PTAktarDeneme" Level="Info" Message="[&quot;PT Aktar denemesi basladi. str_HedefKisi=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot;&quot;]" />\n                                                                  <uix:NClick ActivateBefore="True" ClickType="Single" DisplayName="[INDICATE] Aktar butonu (para/tahsilat)"',
        "faz6 pt aktar log",
    )

    invoke_patterns = [
        (
            '<InArgument x:TypeArguments="x:Boolean" x:Key="in_boolDerdest">[DosyaDurumu.ToUpper.Contains("DERDEST")]</InArgument>\n                                              <OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>',
            '<InArgument x:TypeArguments="x:Boolean" x:Key="in_boolDerdest">[DosyaDurumu.ToUpper.Contains("DERDEST")]</InArgument>\n                                              <InArgument x:TypeArguments="x:String" x:Key="in_strAciklamaNorm">[str_AciklamaNorm]</InArgument>\n                                              <OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>',
        ),
        (
            '<InArgument x:TypeArguments="x:Boolean" x:Key="in_boolDerdest">[DosyaDurumu.ToUpper.Contains("DERDEST")]</InArgument>\n                                                    <OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>',
            '<InArgument x:TypeArguments="x:Boolean" x:Key="in_boolDerdest">[DosyaDurumu.ToUpper.Contains("DERDEST")]</InArgument>\n                                                    <InArgument x:TypeArguments="x:String" x:Key="in_strAciklamaNorm">[str_AciklamaNorm]</InArgument>\n                                                    <OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>',
        ),
    ]
    for old, new in invoke_patterns:
        if old in t and new not in t:
            print("APPLY: invoke aciklama norm")
            t = t.replace(old, new)

    MAIN.write_text(t, encoding="utf-8")
    ET.parse(MAIN)
    dups = [k for k, v in Counter(re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', t)).items() if v > 1]
    if dups:
        raise RuntimeError(f"Duplicate IdRef: {dups}")
    print("Main OK")


def apply_biz():
    t = BIZ.read_text(encoding="utf-8")
    if "in_strAciklamaNorm" not in t:
        t = t.replace(
            '<x:Property Name="in_boolDerdest" Type="InArgument(x:Boolean)" />\n    <x:Property Name="out_strHedefKisi" Type="OutArgument(x:String)" />',
            '<x:Property Name="in_boolDerdest" Type="InArgument(x:Boolean)" />\n    <x:Property Name="in_strAciklamaNorm" Type="InArgument(x:String)" />\n    <x:Property Name="out_strHedefKisi" Type="OutArgument(x:String)" />',
        )
        t = t.replace(
            '      <Variable x:TypeArguments="x:String" Name="str_HedefKisi" />\n    </Sequence.Variables>',
            '      <Variable x:TypeArguments="x:String" Name="str_HedefKisi" />\n      <Variable x:TypeArguments="x:Boolean" Name="bool_RukiyeUygun" />\n    </Sequence.Variables>',
        )
    rukiye_assign = '''    <Assign DisplayName="Assign bool_RukiyeUygun" sap2010:WorkflowViewState.IdRef="Assign_RukiyeUygun">
      <Assign.To><OutArgument x:TypeArguments="x:Boolean">[bool_RukiyeUygun]</OutArgument></Assign.To>
      <Assign.Value><InArgument x:TypeArguments="x:Boolean">[Not (If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains("infaz") OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains("icra") OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains("tensip") OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains("muzekkere") OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains("tebligat"))]</InArgument></Assign.Value>
    </Assign>
'''
    if "Assign_RukiyeUygun" not in t:
        t = t.replace('    <If Condition="[in_boolDerdest]"', rukiye_assign + '    <If Condition="[in_boolDerdest]"', 1)
    old = '''      <If.Else>
        <Assign sap2010:WorkflowViewState.IdRef="Assign_KisiDerdestDegil">
          <Assign.To>
            <OutArgument x:TypeArguments="x:String">[str_HedefKisi]</OutArgument>
          </Assign.To>
          <Assign.Value>
            <InArgument x:TypeArguments="x:String">Rükiye Eser</InArgument>
          </Assign.Value>
        </Assign>
      </If.Else>'''
    new = '''      <If.Else>
        <If Condition="[bool_RukiyeUygun]" sap2010:WorkflowViewState.IdRef="If_RukiyeUygun">
          <If.Then>
            <Assign sap2010:WorkflowViewState.IdRef="Assign_KisiDerdestDegil">
              <Assign.To><OutArgument x:TypeArguments="x:String">[str_HedefKisi]</OutArgument></Assign.To>
              <Assign.Value><InArgument x:TypeArguments="x:String">Rükiye Eser</InArgument></Assign.Value>
            </Assign>
          </If.Then>
          <If.Else>
            <Assign sap2010:WorkflowViewState.IdRef="Assign_KisiRukiyeFiltre">
              <Assign.To><OutArgument x:TypeArguments="x:String">[str_HedefKisi]</OutArgument></Assign.To>
              <Assign.Value><InArgument x:TypeArguments="x:String">[String.Empty]</InArgument></Assign.Value>
            </Assign>
            <ui:LogMessage sap2010:WorkflowViewState.IdRef="LogMessage_RukiyeFiltreEngel" Level="Info" Message="[&quot;Rukiye filtresi: otomatik yonlendirme atlandi. aciklamaNorm=&quot; + If(in_strAciklamaNorm Is Nothing, &quot;(bos)&quot;, in_strAciklamaNorm)]" />
          </If.Else>
        </If>
      </If.Else>'''
    if "If_RukiyeUygun" not in t:
        if 'xmlns:ui="http://schemas.uipath.com/workflow/activities"' not in t:
            t = t.replace(
                'xmlns:sco="clr-namespace:System.Collections.ObjectModel;assembly=System.Private.CoreLib" xmlns:x=',
                'xmlns:sco="clr-namespace:System.Collections.ObjectModel;assembly=System.Private.CoreLib" xmlns:ui="http://schemas.uipath.com/workflow/activities" xmlns:x=',
            )
        t = t.replace(old, new, 1)
    BIZ.write_text(t, encoding="utf-8")
    ET.parse(BIZ)
    print("Business OK")


if __name__ == "__main__":
    apply_main()
    apply_biz()
    print("Done.")
