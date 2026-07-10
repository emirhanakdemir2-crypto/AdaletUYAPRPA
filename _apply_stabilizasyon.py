"""Apply Stabilizasyon Plan Faz 2-7 to Main.xaml and Business_HakimdenKisiye.xaml."""
import re
import shutil
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "Main.xaml"
BIZ = ROOT / "Business_HakimdenKisiye.xaml"

NORM_EXPR = (
    'If(String.IsNullOrEmpty({src}), String.Empty, '
    '{src}.Trim().ToLower(System.Globalization.CultureInfo.GetCultureInfo("tr-TR"))'
    '.Replace("ı","i").Replace("ş","s").Replace("ğ","g").Replace("ü","u").Replace("ö","o").Replace("ç","c"))'
)

ACIKLAMA_NORM = NORM_EXPR.format(src="str_AciklamaNorm")
UI_NORM = NORM_EXPR.format(src="str_{prefix}UiAciklama")


def lit(value):
    return f"&quot;{value}&quot;"


def insert_before_idref(text, idref, insertion, label):
    marker = f'sap2010:WorkflowViewState.IdRef="{idref}"'
    if marker not in text:
        raise RuntimeError(f"IdRef not found: {idref} ({label})")
    if insertion.strip() and idref in re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', insertion):
        if f'IdRef="{idref}"' in insertion and insertion in text:
            print(f"SKIP: {label}")
            return text
    idx = text.find(marker)
    line_start = text.rfind("\n", 0, idx) + 1
    if text[line_start:line_start + len(insertion)] == insertion:
        print(f"SKIP: {label}")
        return text
    print(f"APPLY: {label}")
    return text[:line_start] + insertion + text[line_start:]


def insert_after_activity(text, idref, insertion, label):
    marker = f'sap2010:WorkflowViewState.IdRef="{idref}"'
    idx = text.find(marker)
    if idx == -1:
        raise RuntimeError(f"IdRef not found: {idref} ({label})")
    for end_tag in ("</uix:NClick>", "</ui:UiElementExists>", "</ui:LogMessage>", "</Delay>"):
        close_tag = text.find(end_tag, idx)
        if close_tag != -1:
            end = close_tag + len(end_tag)
            break
    else:
        close_self = text.find("/>", idx)
        if close_self == -1:
            raise RuntimeError(f"Activity end not found after {idref} ({label})")
        end = close_self + 2
    if end < len(text) and text[end] == "\n":
        end += 1
    if insertion in text:
        print(f"SKIP: {label}")
        return text
    print(f"APPLY: {label}")
    return text[:end] + insertion + text[end:]


def wrap_activity_block(text, start_idref, end_marker, open_xml, close_xml, label):
    marker = f'sap2010:WorkflowViewState.IdRef="{start_idref}"'
    if open_xml.strip() in text:
        print(f"SKIP: {label}")
        return text
    start_idx = text.find(marker)
    if start_idx == -1:
        raise RuntimeError(f"Start IdRef not found: {start_idref} ({label})")
    start_line = text.rfind("\n", 0, start_idx) + 1
    end_idx = text.find(end_marker, start_idx)
    if end_idx == -1:
        raise RuntimeError(f"End marker not found after {start_idref}: {end_marker}")
    print(f"APPLY: {label}")
    block = text[start_line:end_idx]
    wrapped = open_xml + block + close_xml
    return text[:start_line] + wrapped + text[end_idx:]


def row_validation(prefix, table_row, expected_dosya, allow_empty_dosya=False):
    ui_dosya = f"str_{prefix}UiDosya"
    ui_aciklama = f"str_{prefix}UiAciklama"
    ui_norm = f"str_{prefix}UiAciklamaNorm"
    bool_match = f"bool_{prefix}SatirEslesme"
    if allow_empty_dosya:
        dosya_match = (
            f"(String.IsNullOrWhiteSpace({expected_dosya}) OrElse "
            f"String.Equals(If(String.IsNullOrWhiteSpace({ui_dosya}), String.Empty, {ui_dosya}.Trim), "
            f"If(String.IsNullOrWhiteSpace({expected_dosya}), String.Empty, {expected_dosya}.Trim), "
            f"StringComparison.OrdinalIgnoreCase))"
        )
    else:
        dosya_match = (
            f"String.Equals(If(String.IsNullOrWhiteSpace({expected_dosya}), String.Empty, {expected_dosya}.Trim), "
            f"If(String.IsNullOrWhiteSpace({ui_dosya}), String.Empty, {ui_dosya}.Trim), "
            f"StringComparison.OrdinalIgnoreCase)"
        )
    match_expr = (
        f"{dosya_match} AndAlso "
        f"String.Equals(If(String.IsNullOrEmpty(str_AciklamaNorm), String.Empty, str_AciklamaNorm), "
        f"If(String.IsNullOrEmpty({ui_norm}), String.Empty, {ui_norm}), StringComparison.Ordinal)"
    )
    norm_assign = NORM_EXPR.format(src=ui_aciklama).replace(ui_aciklama, ui_aciklama)
    return f'''                                <ui:LogMessage DisplayName="Log - {prefix} satir teshis baslangic" sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}SatirTeshisBasla" Level="Info" Message="[&quot;{prefix} satir teshis baslangic. SatirSirasi=&quot; + SatirSirasi.ToString + &quot; tableRow=&quot; + {table_row}.ToString + &quot; beklenen Dosya=&quot; + If(String.IsNullOrWhiteSpace({expected_dosya}), &quot;(bos)&quot;, {expected_dosya}) + &quot; beklenen AciklamaNorm=&quot; + If(String.IsNullOrEmpty(str_AciklamaNorm), &quot;(bos)&quot;, str_AciklamaNorm) + &quot;&quot;]" />
                                <TryCatch DisplayName="{prefix} UI satir okuma (teshis)" sap2010:WorkflowViewState.IdRef="TryCatch_{prefix}UiOku">
                                  <TryCatch.Try>
                                    <Sequence DisplayName="{prefix} UI satir oku ve eslestir" sap2010:WorkflowViewState.IdRef="Sequence_{prefix}UiOkuTry">
                                      <uix:NGetText DisplayName="Get Text Dosya (is listesi {prefix})" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NGetText_{prefix}Dosya" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[{ui_dosya}]" Version="V5">
                                        <uix:NGetText.Target>
                                          <uix:TargetAnchorable DesignTimeRectangle="531, 456, 120, 44" ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="[string.Format(&quot;&lt;java name=&apos;İş Listesi (GNL_IS_001)&apos; role=&apos;internal frame&apos; /&gt;&lt;java role=&apos;table&apos; /&gt;&lt;java role=&apos;label&apos; tableCol=&apos;7&apos; tableRow=&apos;{{0}}&apos; /&gt;&quot;, {table_row})]" Guid="c1d2e3f4-a5b6-7890-cdef-{prefix.lower()}00000001" InformativeScreenshot="612af7ddfb313416407418f26909acbd.jpg" ScopeSelectorArgument="&lt;wnd app=&apos;jp2launcher.exe&apos; cls=&apos;SunAwtFrame&apos; title=&apos;UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*&apos; /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                        </uix:NGetText.Target>
                                      </uix:NGetText>
                                      <uix:NGetText DisplayName="Get Text Aciklama (is listesi {prefix})" HealingAgentBehavior="SameAsCard" sap2010:WorkflowViewState.IdRef="NGetText_{prefix}Aciklama" ScopeIdentifier="d025c0e3-4a8d-4394-b33a-86caed8a219b" TextString="[{ui_aciklama}]" Version="V5">
                                        <uix:NGetText.Target>
                                          <uix:TargetAnchorable DesignTimeRectangle="900, 456, 300, 44" ElementType="Text" ElementVisibilityArgument="Interactive" FullSelectorArgument="[string.Format(&quot;&lt;java name=&apos;İş Listesi (GNL_IS_001)&apos; role=&apos;internal frame&apos; /&gt;&lt;java role=&apos;table&apos; /&gt;&lt;java role=&apos;label&apos; tableCol=&apos;13&apos; tableRow=&apos;{{0}}&apos; /&gt;&quot;, {table_row})]" Guid="d2e3f4a5-b6c7-8901-def0-{prefix.lower()}00000002" InformativeScreenshot="612af7ddfb313416407418f26909acbd.jpg" ScopeSelectorArgument="&lt;wnd app=&apos;jp2launcher.exe&apos; cls=&apos;SunAwtFrame&apos; title=&apos;UYAP - [MHKKATIP] -  EMİRHAN AKDEMİR - AB292500 - [1034142 / Ank*&apos; /&gt;" SearchSteps="Selector" Version="V6" WaitForReadyArgument="Interactive" />
                                        </uix:NGetText.Target>
                                      </uix:NGetText>
                                      <Assign DisplayName="Assign {ui_norm}" sap2010:WorkflowViewState.IdRef="Assign_{prefix}UiAciklamaNorm">
                                        <Assign.To>
                                          <OutArgument x:TypeArguments="x:String">[{ui_norm}]</OutArgument>
                                        </Assign.To>
                                        <Assign.Value>
                                          <InArgument x:TypeArguments="x:String">[{NORM_EXPR.format(src=ui_aciklama)}]</InArgument>
                                        </Assign.Value>
                                      </Assign>
                                      <Assign DisplayName="Assign {bool_match}" sap2010:WorkflowViewState.IdRef="Assign_{prefix}SatirEslesme">
                                        <Assign.To>
                                          <OutArgument x:TypeArguments="x:Boolean">[{bool_match}]</OutArgument>
                                        </Assign.To>
                                        <Assign.Value>
                                          <InArgument x:TypeArguments="x:Boolean">[{match_expr}]</InArgument>
                                        </Assign.Value>
                                      </Assign>
                                    </Sequence>
                                  </TryCatch.Try>
                                  <TryCatch.Catches>
                                    <Catch x:TypeArguments="s:Exception" sap2010:WorkflowViewState.IdRef="Catch_{prefix}UiOku">
                                      <ActivityAction x:TypeArguments="s:Exception">
                                        <ActivityAction.Argument>
                                          <DelegateInArgument x:TypeArguments="s:Exception" Name="exception" />
                                        </ActivityAction.Argument>
                                        <Sequence DisplayName="{prefix} UI satir okuma hatasi" sap2010:WorkflowViewState.IdRef="Sequence_{prefix}UiOkuCatch">
                                          <Assign DisplayName="Assign {prefix} UI okuma bos (hata)" sap2010:WorkflowViewState.IdRef="Assign_{prefix}UiOkuFail">
                                            <Assign.To><OutArgument x:TypeArguments="x:String">[{ui_dosya}]</OutArgument></Assign.To>
                                            <Assign.Value><InArgument x:TypeArguments="x:String">[String.Empty]</InArgument></Assign.Value>
                                          </Assign>
                                          <Assign DisplayName="Assign {prefix} UI aciklama bos (hata)" sap2010:WorkflowViewState.IdRef="Assign_{prefix}UiAciklamaFail">
                                            <Assign.To><OutArgument x:TypeArguments="x:String">[{ui_aciklama}]</OutArgument></Assign.To>
                                            <Assign.Value><InArgument x:TypeArguments="x:String">[String.Empty]</InArgument></Assign.Value>
                                          </Assign>
                                          <Assign DisplayName="Assign {prefix} UI aciklamaNorm bos (hata)" sap2010:WorkflowViewState.IdRef="Assign_{prefix}UiAciklamaNormFail">
                                            <Assign.To><OutArgument x:TypeArguments="x:String">[{ui_norm}]</OutArgument></Assign.To>
                                            <Assign.Value><InArgument x:TypeArguments="x:String">[String.Empty]</InArgument></Assign.Value>
                                          </Assign>
                                          <Assign DisplayName="Assign {bool_match} False (hata)" sap2010:WorkflowViewState.IdRef="Assign_{prefix}SatirEslesmeFail">
                                            <Assign.To><OutArgument x:TypeArguments="x:Boolean">[{bool_match}]</OutArgument></Assign.To>
                                            <Assign.Value><InArgument x:TypeArguments="x:Boolean">[False]</InArgument></Assign.Value>
                                          </Assign>
                                          <ui:LogMessage DisplayName="Log - {prefix} UI satir okunamadi" sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}UiOkuHata" Level="Warn" Message="[&quot;{prefix}: hedef UI satiri okunamadi, tik atlanacak. SatirSirasi=&quot; + SatirSirasi.ToString + &quot; tableRow=&quot; + {table_row}.ToString + &quot; Hata=&quot; + exception.Message + &quot;&quot;]" />
                                        </Sequence>
                                      </ActivityAction>
                                    </Catch>
                                  </TryCatch.Catches>
                                </TryCatch>
                                <ui:LogMessage DisplayName="Log - {prefix} satir eslesme sonucu" sap2010:WorkflowViewState.IdRef="LogMessage_{prefix}SatirEslesme" Level="Info" Message="[&quot;{prefix} satir teshis sonuc. UI Dosya=&quot; + If(String.IsNullOrWhiteSpace({ui_dosya}), &quot;(bos/okunamadi)&quot;, {ui_dosya}) + &quot; UI AciklamaNorm=&quot; + If(String.IsNullOrEmpty({ui_norm}), &quot;(bos)&quot;, {ui_norm}) + &quot; eslesme=&quot; + {bool_match}.ToString + &quot;&quot;]" />
'''


def if_wrapper_open(bool_var, if_id, seq_id, display):
    return f'''                                <If Condition="[{bool_var}]" sap2010:WorkflowViewState.IdRef="{if_id}">
                                  <If.Then>
                                    <Sequence DisplayName="{display}" sap2010:WorkflowViewState.IdRef="{seq_id}">
'''


def if_wrapper_close(log_id, log_display, msg_expr):
    return f'''                                    </Sequence>
                                  </If.Then>
                                  <If.Else>
                                    <ui:LogMessage DisplayName="{log_display}" sap2010:WorkflowViewState.IdRef="{log_id}" Level="Warn" Message="[{msg_expr}]" />
                                  </If.Else>
                                </If>
'''


def popup_exists_before(click_idref, bool_var, exists_id, selector, label, timeout=15000):
    return "", ""


def apply_main():
    text = MAIN.read_text(encoding="utf-8")

    vars_block = """
                      <Variable x:TypeArguments="x:String" Name="str_EvrakUiDosya" />
                      <Variable x:TypeArguments="x:String" Name="str_EvrakUiAciklama" />
                      <Variable x:TypeArguments="x:String" Name="str_EvrakUiAciklamaNorm" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_EvrakSatirEslesme" />
                      <Variable x:TypeArguments="x:String" Name="str_OcrUiDosya" />
                      <Variable x:TypeArguments="x:String" Name="str_OcrUiAciklama" />
                      <Variable x:TypeArguments="x:String" Name="str_OcrUiAciklamaNorm" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_OcrSatirEslesme" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_NotEkleHazir" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_PopupEvetGorunur" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_PopupTamamGorunur" />
                      <Variable x:TypeArguments="x:Boolean" Name="bool_IsListesiDonusOk" />
                      <Variable x:TypeArguments="x:Int32" Default="0" Name="int_PTAktarDeneme" />
                      <Variable x:TypeArguments="x:Int32" Default="2" Name="int_PTAktarMaxDeneme" />
"""
    anchor = '                      <Variable x:TypeArguments="x:Boolean" Name="bool_PTSatirEslesme" />\n                      <Variable x:TypeArguments="x:Boolean" Name="bool_SatirGorunur" />'
    if "bool_EvrakSatirEslesme" not in text:
        print("APPLY: stabilizasyon variables")
        text = text.replace(
            anchor,
            '                      <Variable x:TypeArguments="x:Boolean" Name="bool_PTSatirEslesme" />' + vars_block + "                      <Variable x:TypeArguments=\"x:Boolean\" Name=\"bool_SatirGorunur\" />",
            1,
        )
    else:
        print("SKIP: stabilizasyon variables")

    # Faz 2 - Evrak row validation + wrap NClick_12 block
    evrak_val = row_validation(
        "Evrak",
        "SatirSirasi",
        "If(String.IsNullOrWhiteSpace(str_DosyaNo), str_SatirAnahtarDosya, str_DosyaNo)",
    )
    text = insert_before_idref(text, "NClick_12", evrak_val, "faz2 evrak satir teshis")
    text = wrap_activity_block(
        text,
        "NClick_12",
        '                                    </Sequence>\n                                  </If.Then>\n                                  <If.Else>\n                                <ui:LogMessage DisplayName="PERF - Yonlendirme"',
        if_wrapper_open("bool_EvrakSatirEslesme", "If_EvrakSatirEslesme", "Sequence_EvrakSatirEslesmeThen", "Evrak satir eslesti - devam"),
        if_wrapper_close(
            "LogMessage_EvrakSatirEslesmedi",
            "Log - Evrak satir eslesmedi",
            '&quot;Evrak: is listesi satiri Dosya/Aciklama eslesmedi; tiklama ve yonlendirme atlandi. SatirSirasi=&quot; + SatirSirasi.ToString + &quot; UI Dosya=&quot; + If(String.IsNullOrWhiteSpace(str_EvrakUiDosya), &quot;(bos)&quot;, str_EvrakUiDosya) + &quot; beklenen=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya), str_DosyaNo) + &quot;&quot;',
        ),
        "faz2 evrak satir eslesme kapisi",
    )

    # Faz 3 - OCR row validation + wrap NClick_32 block
    ocr_val = row_validation("Ocr", "SatirSirasi", "str_SatirAnahtarDosya", allow_empty_dosya=True)
    text = insert_before_idref(text, "NClick_32", ocr_val, "faz3 ocr satir teshis")
    text = wrap_activity_block(
        text,
        "NClick_32",
        '                                    </Sequence>\n                                  </If.Then>\n                                  <If.Else>\n                                    <ui:LogMessage DisplayName="Log - OCR satir gorunur degil"',
        if_wrapper_open("bool_OcrSatirEslesme", "If_OcrSatirEslesme", "Sequence_OcrSatirEslesmeThen", "OCR satir eslesti - devam"),
        if_wrapper_close(
            "LogMessage_OcrSatirEslesmedi",
            "Log - OCR satir eslesmedi",
            '&quot;OCR: is listesi satiri Aciklama/Dosya eslesmedi; evrak acma atlandi. SatirSirasi=&quot; + SatirSirasi.ToString + &quot; UI AciklamaNorm=&quot; + If(String.IsNullOrEmpty(str_OcrUiAciklamaNorm), &quot;(bos)&quot;, str_OcrUiAciklamaNorm) + &quot;&quot;',
        ),
        "faz3 ocr satir eslesme kapisi",
    )

    # Faz 4 - Not Ekle bekleme + NClick_11 kapisi
    not_exists = '''                                <ui:UiElementExists DisplayName="Element Exists - Not checkbox hazir" Exists="[bool_NotEkleHazir]" sap2010:WorkflowViewState.IdRef="UiElementExists_NotEkleHazir">
                                  <ui:UiElementExists.Target>
                                    <ui:Target ClippingRegion="{x:Null}" Element="{x:Null}" Id="a1b2c3d4-not-ekle-hazir" Selector="&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='Birim Gelen Evrak Kayıt İşlemleri (EVR_GNL_004)' role='internal frame' /&gt;&lt;java hasTableAncestor='0' role='page tab list' /&gt;&lt;java name='Notlar (1)' role='page tab' /&gt;&lt;java name=' İlgisi nedeniyle gönderilmiştir.' role='check box' checked='true' /&gt;" TimeoutMS="15000">
                                      <ui:Target.WaitForReady><InArgument x:TypeArguments="ui:WaitForReady" /></ui:Target.WaitForReady>
                                    </ui:Target>
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <If Condition="[bool_NotEkleHazir]" sap2010:WorkflowViewState.IdRef="If_NotEkleHazir">
                                  <If.Then>
                                    <Sequence DisplayName="Not Ekle hazir - yonlendir" sap2010:WorkflowViewState.IdRef="Sequence_NotEkleHazirThen">
'''
    not_close = '''                                    </Sequence>
                                  </If.Then>
                                  <If.Else>
                                    <ui:LogMessage DisplayName="Log - Not Ekle hazir degil" sap2010:WorkflowViewState.IdRef="LogMessage_NotEkleHazirDegil" Level="Warn" Message="[&quot;Not Ekle checkbox hazir degil; Isi Yonlendir atlandi. SatirSirasi=&quot; + SatirSirasi.ToString + &quot; DosyaNo=&quot; + If(String.IsNullOrWhiteSpace(str_DosyaNo), &quot;(bos)&quot;, str_DosyaNo) + &quot;&quot;]" />
                                  </If.Else>
                                </If>
'''
    text = insert_before_idref(text, "Delay_3", not_exists, "faz4 not ekle exists baslangic")
    text = wrap_activity_block(
        text,
        "Delay_3",
        '                                      <If Condition="[Not String.IsNullOrWhiteSpace(str_HedefKisi)]" sap:VirtualizedContainerService.HintSize="488,442" sap2010:WorkflowViewState.IdRef="If_KisiSecimi">',
        "",
        not_close,
        "faz4 not ekle yonlendir kapisi",
    )

    # Faz 5 - Popup / kapatma beklemeleri
    popup_evet_sel = "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='Dikkat!' role='internal frame' /&gt;&lt;java name='Evet' role='push button' /&gt;"
    popup_tamam_sel = "&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Aktarma İşlemi' role='internal frame' /&gt;&lt;java name='Tamam  ' role='push button' /&gt;"
    is_listesi_sel = "[string.Format(&quot;&lt;wnd app='jp2launcher.exe' cls='SunAwtFrame' title='UYAP - [MHKKATIP]*' /&gt;&lt;java name='İş Listesi (GNL_IS_001)' role='internal frame' /&gt;&lt;java role='table' /&gt;&lt;java role='label' tableRow='{0}' /&gt;&quot;, SatirSirasi)]"

    def popup_gate(click_id, bool_name, exists_id, selector, log_id, log_msg, timeout=15000):
        block = f'''                                <ui:UiElementExists DisplayName="Element Exists - popup/onay" Exists="[{bool_name}]" sap2010:WorkflowViewState.IdRef="{exists_id}">
                                  <ui:UiElementExists.Target>
                                    <ui:Target ClippingRegion="{{x:Null}}" Element="{{x:Null}}" Id="{exists_id}-target" Selector="{selector}" TimeoutMS="{timeout}">
                                      <ui:Target.WaitForReady><InArgument x:TypeArguments="ui:WaitForReady" /></ui:Target.WaitForReady>
                                    </ui:Target>
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <If Condition="[{bool_name}]" sap2010:WorkflowViewState.IdRef="If_{exists_id}">
                                  <If.Then>
'''
        close = f'''                                  </If.Then>
                                  <If.Else>
                                    <ui:LogMessage DisplayName="Log - popup gorunmedi" sap2010:WorkflowViewState.IdRef="{log_id}" Level="Warn" Message="[{log_msg}]" />
                                  </If.Else>
                                </If>
'''
        return block, close

    for click_id, bool_name, exists_id, selector, log_id, msg in [
        ("NClick_39", "bool_PopupEvetGorunur", "UiElementExists_PopupEvetOcr", popup_evet_sel, "LogMessage_PopupEvetOcrYok", '&quot;OCR evrak kapat: Evet popup gorunmedi; tik atlandi.&quot; + &quot;&quot;'),
        ("NClick_21", "bool_PopupEvetGorunur", "UiElementExists_PopupEvetEvrak", popup_evet_sel, "LogMessage_PopupEvetEvrakYok", '&quot;Evrak yonlendir: Evet popup gorunmedi; tik atlandi.&quot; + &quot;&quot;'),
        ("NClick_PTEvet", "bool_PopupEvetGorunur", "UiElementExists_PopupEvetPTGate", popup_evet_sel, "LogMessage_PopupEvetPTYok", '&quot;PT aktarim: Evet popup gorunmedi; tik atlandi.&quot; + &quot;&quot;'),
        ("NClick_PTTamam", "bool_PopupTamamGorunur", "UiElementExists_PopupTamamPT", popup_tamam_sel, "LogMessage_PopupTamamPTYok", '&quot;PT aktarim: Tamam popup gorunmedi; tik atlandi.&quot; + &quot;&quot;'),
    ]:
        open_b, close_b = popup_gate(click_id, bool_name, exists_id, selector, log_id, msg)
        text = insert_before_idref(text, click_id, open_b, f"faz5 popup gate {click_id}")
        text = insert_after_activity(text, click_id, close_b, f"faz5 popup gate close {click_id}")

    is_listesi_check = f'''                                <ui:UiElementExists DisplayName="Element Exists - is listesine donus" Exists="[bool_IsListesiDonusOk]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiDonusEvrak">
                                  <ui:UiElementExists.Target>
                                    <ui:Target ClippingRegion="{{x:Null}}" Element="{{x:Null}}" Id="is-listesi-donus-evrak" Selector="{is_listesi_sel}" TimeoutMS="15000">
                                      <ui:Target.WaitForReady><InArgument x:TypeArguments="ui:WaitForReady" /></ui:Target.WaitForReady>
                                    </ui:Target>
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <ui:LogMessage DisplayName="Log - Is listesine donus sonucu (evrak)" sap2010:WorkflowViewState.IdRef="LogMessage_IsListesiDonusEvrak" Level="Info" Message="[&quot;Hukuk kapatma sonrasi is listesi donus. gorunur=&quot; + bool_IsListesiDonusOk.ToString + &quot; SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;]" />
'''
    text = insert_after_activity(text, "NClick_4", is_listesi_check, "faz5 is listesi donus evrak")

    is_listesi_pt = f'''                                <ui:UiElementExists DisplayName="Element Exists - is listesine donus (PT)" Exists="[bool_IsListesiDonusOk]" sap2010:WorkflowViewState.IdRef="UiElementExists_IsListesiDonusPT">
                                  <ui:UiElementExists.Target>
                                    <ui:Target ClippingRegion="{{x:Null}}" Element="{{x:Null}}" Id="is-listesi-donus-pt" Selector="{is_listesi_sel}" TimeoutMS="15000">
                                      <ui:Target.WaitForReady><InArgument x:TypeArguments="ui:WaitForReady" /></ui:Target.WaitForReady>
                                    </ui:Target>
                                  </ui:UiElementExists.Target>
                                </ui:UiElementExists>
                                <ui:LogMessage DisplayName="Log - Is listesine donus sonucu (PT)" sap2010:WorkflowViewState.IdRef="LogMessage_IsListesiDonusPT" Level="Info" Message="[&quot;PT hukuk kapatma sonrasi is listesi donus. gorunur=&quot; + bool_IsListesiDonusOk.ToString + &quot; SatirSirasi=&quot; + SatirSirasi.ToString + &quot;&quot;]" />
'''
    text = insert_after_activity(text, "NClick_PTKapat", is_listesi_pt, "faz5 is listesi donus pt")

    # Faz 6 - PT Aktar log/retry ince ayar
    pt_aktar_log = '''                                <ui:LogMessage DisplayName="Log - PT Aktar denemesi" sap2010:WorkflowViewState.IdRef="LogMessage_PTAktarDeneme" Level="Info" Message="[&quot;PT Aktar/Tamam denemesi. deneme=&quot; + (int_PTAktarDeneme + 1).ToString + &quot;/&quot; + int_PTAktarMaxDeneme.ToString + &quot; str_HedefKisi=&quot; + If(String.IsNullOrWhiteSpace(str_HedefKisi), &quot;(bos)&quot;, str_HedefKisi) + &quot;&quot;]" />
'''
    text = insert_before_idref(text, "NClick_PTAktar", pt_aktar_log, "faz6 pt aktar deneme log")

    # Pass aciklama to Business_HakimdenKisiye (Faz 7 prep in Main)
    old_invoke = '<InArgument x:TypeArguments="x:Boolean" x:Key="in_boolDerdest">[DosyaDurumu.ToUpper.Contains("DERDEST")]</InArgument>\n                                              <OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>'
    new_invoke = old_invoke.replace(
        '<OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>',
        '<InArgument x:TypeArguments="x:String" x:Key="in_strAciklamaNorm">[str_AciklamaNorm]</InArgument>\n                                              <OutArgument x:TypeArguments="x:String" x:Key="out_strHedefKisi">[str_HedefKisi]</OutArgument>',
    )
    if 'in_strAciklamaNorm' not in text:
        print("APPLY: invoke aciklama norm (evrak+pt)")
        text = text.replace(old_invoke, new_invoke)
    else:
        print("SKIP: invoke aciklama norm")

    MAIN.write_text(text, encoding="utf-8")
    ET.parse(MAIN)
    ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', text)
    dups = [k for k, v in Counter(ids).items() if v > 1]
    if dups:
        raise RuntimeError(f"Duplicate IdRef in Main: {dups}")
    print("Main.xml: XML OK, no duplicate IdRef")


def apply_business():
    text = BIZ.read_text(encoding="utf-8")
    if "in_strAciklamaNorm" not in text:
        print("APPLY: Business in_strAciklamaNorm")
        text = text.replace(
            '<x:Property Name="in_boolDerdest" Type="InArgument(x:Boolean)" />\n    <x:Property Name="out_strHedefKisi" Type="OutArgument(x:String)" />',
            '<x:Property Name="in_boolDerdest" Type="InArgument(x:Boolean)" />\n    <x:Property Name="in_strAciklamaNorm" Type="InArgument(x:String)" />\n    <x:Property Name="out_strHedefKisi" Type="OutArgument(x:String)" />',
            1,
        )
        text = text.replace(
            '      <Variable x:TypeArguments="x:String" Name="str_HedefKisi" />\n    </Sequence.Variables>',
            '      <Variable x:TypeArguments="x:String" Name="str_HedefKisi" />\n      <Variable x:TypeArguments="x:Boolean" Name="bool_RukiyeUygun" />\n    </Sequence.Variables>',
            1,
        )
    else:
        print("SKIP: Business in_strAciklamaNorm")

    rukiye_filter = '''    <Assign DisplayName="Assign bool_RukiyeUygun" sap2010:WorkflowViewState.IdRef="Assign_RukiyeUygun">
      <Assign.To>
        <OutArgument x:TypeArguments="x:Boolean">[bool_RukiyeUygun]</OutArgument>
      </Assign.To>
      <Assign.Value>
        <InArgument x:TypeArguments="x:Boolean">[Not (If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains(&quot;infaz&quot;) OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains(&quot;icra&quot;) OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains(&quot;tensip&quot;) OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains(&quot;muzekkere&quot;) OrElse If(in_strAciklamaNorm Is Nothing, String.Empty, in_strAciklamaNorm).Contains(&quot;tebligat&quot;))]</InArgument>
      </Assign.Value>
    </Assign>
'''
    if "Assign_RukiyeUygun" not in text:
        print("APPLY: Business Rukiye filter assign")
        text = text.replace(
            '    <If Condition="[in_boolDerdest]" sap2010:WorkflowViewState.IdRef="If_Derdest">',
            rukiye_filter + '    <If Condition="[in_boolDerdest]" sap2010:WorkflowViewState.IdRef="If_Derdest">',
            1,
        )

    old_rukiye = '''      <If.Else>
        <Assign sap2010:WorkflowViewState.IdRef="Assign_KisiDerdestDegil">
          <Assign.To>
            <OutArgument x:TypeArguments="x:String">[str_HedefKisi]</OutArgument>
          </Assign.To>
          <Assign.Value>
            <InArgument x:TypeArguments="x:String">Rükiye Eser</InArgument>
          </Assign.Value>
        </Assign>
      </If.Else>'''

    new_rukiye = '''      <If.Else>
        <If Condition="[bool_RukiyeUygun]" sap2010:WorkflowViewState.IdRef="If_RukiyeUygun">
          <If.Then>
            <Assign sap2010:WorkflowViewState.IdRef="Assign_KisiDerdestDegil">
              <Assign.To>
                <OutArgument x:TypeArguments="x:String">[str_HedefKisi]</OutArgument>
              </Assign.To>
              <Assign.Value>
                <InArgument x:TypeArguments="x:String">Rükiye Eser</InArgument>
              </Assign.Value>
            </Assign>
          </If.Then>
          <If.Else>
            <Assign sap2010:WorkflowViewState.IdRef="Assign_KisiRukiyeFiltre">
              <Assign.To>
                <OutArgument x:TypeArguments="x:String">[str_HedefKisi]</OutArgument>
              </Assign.To>
              <Assign.Value>
                <InArgument x:TypeArguments="x:String">[String.Empty]</InArgument>
              </Assign.Value>
            </Assign>
            <ui:LogMessage DisplayName="Log - Rukiye filtresi engelledi" sap2010:WorkflowViewState.IdRef="LogMessage_RukiyeFiltreEngel" Level="Info" Message="[&quot;Non-DERDEST ama Rukiye filtresi nedeniyle otomatik yonlendirme atlandi. aciklamaNorm=&quot; + If(in_strAciklamaNorm Is Nothing, &quot;(bos)&quot;, in_strAciklamaNorm)]" />
          </If.Else>
        </If>
      </If.Else>'''

    if "If_RukiyeUygun" not in text:
        print("APPLY: Business Rukiye gate")
        text = text.replace(old_rukiye, new_rukiye, 1)
    else:
        print("SKIP: Business Rukiye gate")

    BIZ.write_text(text, encoding="utf-8")
    ET.parse(BIZ)
    ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', text)
    dups = [k for k, v in Counter(ids).items() if v > 1]
    if dups:
        raise RuntimeError(f"Duplicate IdRef in Business: {dups}")
    print("Business_HakimdenKisiye.xaml: XML OK")


def main():
    apply_main()
    apply_business()
    print("Done.")


if __name__ == "__main__":
    main()
