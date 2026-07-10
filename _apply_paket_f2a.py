# -*- coding: utf-8 -*-
"""Paket F2-A: Runtime perf/olay loglari - Main.xaml only."""
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

MAIN = Path(r"c:\Users\ab292500\Documents\UiPath\Sanal_Katip\Main.xaml")

ACIKLAMA_KISA = (
    'If(String.IsNullOrEmpty(str_SatirAnahtarAciklama), &quot;(bos)&quot;, '
    'If(str_SatirAnahtarAciklama.Length > 40, str_SatirAnahtarAciklama.Substring(0, 40), str_SatirAnahtarAciklama))'
)
DOSYA_NO = 'If(String.IsNullOrWhiteSpace(str_SatirAnahtarDosya), &quot;(bos)&quot;, str_SatirAnahtarDosya)'
YOL = 'If(String.IsNullOrEmpty(str_PerfYol), &quot;Normal&quot;, str_PerfYol)'


def lit(value):
    return f"&quot;{value}&quot;"


def retry_sebep_expr():
    return (
        "If(bool_HukukAcikSatirSonu, "
        + lit("HukukAcik")
        + ", If(bool_PopupAcikSatirSonu, "
        + lit("PopupAcik")
        + ", If(bool_YonlendirAcikSatirSonu, "
        + lit("YonlendirAcik")
        + ", If(bool_IsAktarimiAcikSatirSonu, "
        + lit("AktarimAcik")
        + ", If(Not bool_IsListesiGorunurSatirSonu, "
        + lit("IsListesiYok")
        + ", "
        + lit("EkranKirli")
        + ")))))"
    )


def esas_guvenli_sonuc():
    return f"If(bool_EsasNoGuvenli, {lit('EsasGuvenli')}, {lit('EsasGuvenliDegil')})"


def perf_msg(blok, dt_var, retry_expr, sonuc):
    return (
        f'[&quot;PERF | BlokAdi={blok} | SatirSirasi=&quot; + SatirSirasi.ToString + '
        f'&quot; | SureMs=&quot; + (DateTime.Now - {dt_var}).TotalMilliseconds.ToString(&quot;F0&quot;) + '
        f'&quot; | Yol=&quot; + {YOL} + '
        f'&quot; | DosyaNo=&quot; + {DOSYA_NO} + '
        f'&quot; | AciklamaKisa=&quot; + {ACIKLAMA_KISA} + '
        f'&quot; | RetryCount=&quot; + {retry_expr} + '
        f'&quot; | Sonuc=&quot; + {sonuc} + &quot;&quot;]'
    )


def olay_msg(olay, extra=""):
    msg = (
        f'[&quot;OLAY | Olay={olay} | SatirSirasi=&quot; + SatirSirasi.ToString + '
        f'&quot; | DosyaNo=&quot; + {DOSYA_NO} + '
        f'&quot; | AciklamaKisa=&quot; + {ACIKLAMA_KISA}'
    )
    if extra:
        msg += f' + {extra}'
    msg += ' + &quot;&quot;]'
    return msg


def assign_dt(var, idref):
    return (
        f'                                <Assign DisplayName="Assign {var} (perf baslangic)" sap2010:WorkflowViewState.IdRef="{idref}">\n'
        f'                                  <Assign.To>\n'
        f'                                    <OutArgument x:TypeArguments="s:DateTime">[{var}]</OutArgument>\n'
        f'                                  </Assign.To>\n'
        f'                                  <Assign.Value>\n'
        f'                                    <InArgument x:TypeArguments="s:DateTime">[DateTime.Now]</InArgument>\n'
        f'                                  </Assign.Value>\n'
        f'                                </Assign>\n'
    )


def assign_str(to_var, value_expr, idref, display):
    return (
        f'                                <Assign DisplayName="{display}" sap2010:WorkflowViewState.IdRef="{idref}">\n'
        f'                                  <Assign.To>\n'
        f'                                    <OutArgument x:TypeArguments="x:String">[{to_var}]</OutArgument>\n'
        f'                                  </Assign.To>\n'
        f'                                  <Assign.Value>\n'
        f'                                    <InArgument x:TypeArguments="x:String">[{value_expr}]</InArgument>\n'
        f'                                  </Assign.Value>\n'
        f'                                </Assign>\n'
    )


def log_perf(idref, display, blok, dt_var, retry_expr, sonuc, level="Info"):
    return (
        f'                                <ui:LogMessage DisplayName="{display}" sap2010:WorkflowViewState.IdRef="{idref}" '
        f'Level="{level}" Message="{perf_msg(blok, dt_var, retry_expr, sonuc)}" />\n'
    )


def log_olay(idref, display, olay, extra="", level="Info"):
    return (
        f'                                <ui:LogMessage DisplayName="{display}" sap2010:WorkflowViewState.IdRef="{idref}" '
        f'Level="{level}" Message="{olay_msg(olay, extra)}" />\n'
    )


def insert_before_idref(text, idref, insertion, label):
    token = f'sap2010:WorkflowViewState.IdRef="{idref}"'
    if idref in insertion and text.count(token) > 1 and insertion.count(token) == 1:
        pass
    if f'sap2010:WorkflowViewState.IdRef="{idref.split("_")[0]}' in insertion:
        pass
    if insertion.strip() and idref in [x.split('"')[0] for x in re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', insertion)]:
        if insertion in text:
            print(f"SKIP: {label}")
            return text
    marker = f'sap2010:WorkflowViewState.IdRef="{idref}"'
    if marker not in text:
        raise RuntimeError(f"IdRef not found: {idref} ({label})")
    idx = text.find(marker)
    line_start = text.rfind("\n", 0, idx) + 1
    chunk = insertion
    if text[line_start:line_start + len(chunk)] == chunk:
        print(f"SKIP: {label}")
        return text
    print(f"APPLY: {label}")
    return text[:line_start] + chunk + text[line_start:]


def insert_after_activity(text, idref, insertion, label):
    marker = f'sap2010:WorkflowViewState.IdRef="{idref}"'
    if marker not in text:
        raise RuntimeError(f"IdRef not found: {idref} ({label})")
    idx = text.find(marker)
    close = text.find("/>", idx)
    if close == -1:
        raise RuntimeError(f"Self-closing end not found after {idref} ({label})")
    end = close + 2
    if end < len(text) and text[end] == "\n":
        end += 1
    if insertion in text:
        print(f"SKIP: {label}")
        return text
    print(f"APPLY: {label}")
    return text[:end] + insertion + text[end:]


VARS_BLOCK = """
                      <Variable x:TypeArguments="s:DateTime" Name="dt_SatirToplamBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_AciklamaFiltreBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_DirectHukukBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_OcrHukukBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_OcrEvrakBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_PTHukukBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_EvrakAcmaBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_NotEkleBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_YonlendirBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_PTKatipBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_PTAktarBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_HukukCleanupBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_DirectEsasRetryTurBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_PTKatipRetryTurBaslangic" />
                      <Variable x:TypeArguments="s:DateTime" Name="dt_HukukRecoveryBaslangic" />
                      <Variable x:TypeArguments="x:String" Name="str_PerfYol" />
                      <Variable x:TypeArguments="x:String" Name="str_SatirRetrySebebi" />
"""


def main():
    text = MAIN.read_text(encoding="utf-8")

    anchor = '                      <Variable x:TypeArguments="x:String" Name="str_HukukUiSiraDirect" />\n                    </Sequence.Variables>'
    if "dt_SatirToplamBaslangic" not in text:
        print("APPLY: perf variables")
        text = text.replace(anchor, '                      <Variable x:TypeArguments="x:String" Name="str_HukukUiSiraDirect" />' + VARS_BLOCK + "                    </Sequence.Variables>", 1)
    else:
        print("SKIP: perf variables")

    text = insert_before_idref(text, "If_AciklamaKolonu", assign_dt("dt_AciklamaFiltreBaslangic", "Assign_AciklamaFiltreBaslangic"), "aciklama filtresi baslangic")
    text = insert_before_idref(
        text,
        "Assign_SatirAnahtarDosya",
        log_perf("LogMessage_PerfAciklamaFiltre", "PERF - Aciklama filtresi", "AciklamaFiltresi", "dt_AciklamaFiltreBaslangic", f'If(bool_SatirIslenebilir, {lit("0")}, {lit("Atlandi")})', f'If(bool_SatirIslenebilir, {lit("Gecerli")}, {lit("Atlandi")})'),
        "aciklama filtresi bitis",
    )

    text = insert_before_idref(text, "LogMessage_RowStart", log_olay("LogMessage_OlaySatirBasladi", "OLAY - Satir basladi", "SatirBasladi"), "satir basladi olay")

    text = insert_before_idref(
        text,
        "Sequence_SatirRetryBody",
        assign_dt("dt_SatirToplamBaslangic", "Assign_SatirToplamBaslangic")
        + log_olay("LogMessage_OlaySatirRetryIterasyon", "OLAY - Satir retry iterasyonu", "SatirRetryIterasyonBasladi", f'&quot; | Deneme=&quot; + (int_SatirDenemeSayisi + 1).ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString'),
        "satir retry govdesi baslangic",
    )

    text = insert_before_idref(
        text,
        "LogMessage_SatirRetry",
        assign_str(
            "str_SatirRetrySebebi",
            retry_sebep_expr(),
            "Assign_SatirRetrySebebi",
            "Assign str_SatirRetrySebebi (perf)",
        )
        + log_olay(
            "LogMessage_OlaySatirRetryBasladi",
            "OLAY - Satir retry basladi",
            "SatirRetryBasladi",
            f'&quot; | Deneme=&quot; + (int_SatirDenemeSayisi + 1).ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString + &quot; | Sebep=&quot; + If(String.IsNullOrEmpty(str_SatirRetrySebebi), {lit("(bilinmiyor)")}, str_SatirRetrySebebi) + &quot; | IsListesi=&quot; + bool_IsListesiGorunurSatirSonu.ToString + &quot; Hukuk=&quot; + bool_HukukAcikSatirSonu.ToString + &quot; Aktarim=&quot; + bool_IsAktarimiAcikSatirSonu.ToString + &quot; Yonlendir=&quot; + bool_YonlendirAcikSatirSonu.ToString + &quot; Popup=&quot; + bool_PopupAcikSatirSonu.ToString',
        )
        + log_perf(
            "LogMessage_PerfSatirRetryBasladi",
            "PERF - Satir retry basladi",
            "SatirRetryBasladi",
            "dt_SatirToplamBaslangic",
            "int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString",
            f'If(String.IsNullOrEmpty(str_SatirRetrySebebi), {lit("Retry")}, str_SatirRetrySebebi)',
            "Warn",
        ),
        "satir retry detay",
    )

    text = insert_before_idref(
        text,
        "Assign_SatirDenemeArtir",
        log_olay(
            "LogMessage_OlaySatirRetryBitti",
            "OLAY - Satir retry turu bitti",
            "SatirRetryTuruBitti",
            f'&quot; | Deneme=&quot; + int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString + &quot; | Sebep=&quot; + If(String.IsNullOrEmpty(str_SatirRetrySebebi), {lit("(bilinmiyor)")}, str_SatirRetrySebebi)',
        ),
        "satir retry tur bitis",
    )

    text = insert_before_idref(
        text,
        "LogMessage_HukukDirect",
        assign_str("str_PerfYol", lit("Direct"), "Assign_PerfYolDirect", "Assign str_PerfYol=Direct (perf)")
        + assign_dt("dt_DirectHukukBaslangic", "Assign_DirectHukukBaslangic")
        + log_olay("LogMessage_OlayDirectYolu", "OLAY - Direct hukuk yolu", "DirectYoluKullanildi"),
        "direct hukuk baslangic",
    )
    text = insert_before_idref(
        text,
        "Sequence_11",
        log_perf(
            "LogMessage_PerfDirectHukuk",
            "PERF - Direct hukuk arama",
            "DirectHukukArama",
            "dt_DirectHukukBaslangic",
            "int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString",
            f'If(bool_EsasNoGuvenli, {lit("EsasGuvenli")}, {lit("EsasGuvenliDegil")})',
        ),
        "direct hukuk bitis",
    )

    text = insert_before_idref(text, "Assign_DirectEsasRetryInc", assign_dt("dt_DirectEsasRetryTurBaslangic", "Assign_DirectEsasRetryTurBaslangic"), "direct esas retry tur baslangic")
    text = insert_before_idref(
        text,
        "LogMessage_DirectEsasStaleRetry",
        log_olay("LogMessage_OlayDirectStaleRetryBasladi", "OLAY - Direct stale/retry basladi", "DirectStaleRetryBasladi", f'&quot; | Deneme=&quot; + int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString + &quot; | stale=&quot; + bool_DirectStaleSonuc.ToString'),
        "direct stale retry olay",
    )
    text = insert_before_idref(
        text,
        "If_DirectEsasEslestiRetry",
        log_perf(
            "LogMessage_PerfDirectEsasRetryTur",
            "PERF - Direct esas retry turu",
            "DirectEsasRetryTur",
            "dt_DirectEsasRetryTurBaslangic",
            "int_DirectEsasRetrySayisi.ToString + &quot;/&quot; + int_DirectEsasMaxRetry.ToString",
            f'If(bool_EsasNoGuvenli, {lit("Eslesti")}, If(bool_DirectStaleSonuc, {lit("Stale")}, {lit("Eslesmedi")}))',
        ),
        "direct esas retry tur perf",
    )

    text = insert_before_idref(text, "TryCatch_HukukKapatDirect", assign_dt("dt_HukukCleanupBaslangic", "Assign_HukukCleanupBaslangicDirect"), "hukuk cleanup direct baslangic")
    text = insert_after_activity(
        text,
        "LogMessage_HukukCleanupOkDirect",
        log_perf("LogMessage_PerfHukukCleanupDirect", "PERF - Hukuk cleanup Direct", "HukukCleanupDirect", "dt_HukukCleanupBaslangic", "int_DirectEsasRetrySayisi.ToString", f'If(bool_IsListesiGorunurHukukCleanup, {lit("Temizlendi")}, {lit("Basarisiz")})'),
        "hukuk cleanup direct perf",
    )

    text = insert_before_idref(
        text,
        "LogMessage_OcrPath",
        assign_str("str_PerfYol", lit("OCR"), "Assign_PerfYolOcr", "Assign str_PerfYol=OCR (perf)")
        + assign_dt("dt_OcrEvrakBaslangic", "Assign_OcrEvrakBaslangic")
        + log_olay("LogMessage_OlayOcrYolu", "OLAY - OCR yolu", "OCRYoluKullanildi"),
        "ocr yolu baslangic",
    )
    text = insert_before_idref(
        text,
        "If_SatirDongusuDevamOcrHukuk",
        log_perf("LogMessage_PerfOcrEvrakAcma", "PERF - OCR evrak acma", "OcrEvrakAcma", "dt_OcrEvrakBaslangic", lit("0"), f'If(bool_SatirGorunur, {lit("Tamamlandi")}, {lit("SatirGorunurDegil")})'),
        "ocr evrak bitis",
    )
    text = insert_before_idref(text, "Sequence_SatirDongusuDevamOcrHukukThen", assign_dt("dt_OcrHukukBaslangic", "Assign_OcrHukukBaslangic"), "ocr hukuk baslangic")
    text = insert_before_idref(
        text,
        "LogMessage_OcrHukukDonguDurdu",
        log_perf("LogMessage_PerfOcrHukuk", "PERF - OCR hukuk arama", "OcrHukukArama", "dt_OcrHukukBaslangic", lit("0"), esas_guvenli_sonuc()),
        "ocr hukuk bitis",
    )
    text = insert_before_idref(text, "TryCatch_HukukKapatOcr", assign_dt("dt_HukukCleanupBaslangic", "Assign_HukukCleanupBaslangicOcr"), "hukuk cleanup ocr baslangic")
    text = insert_after_activity(
        text,
        "LogMessage_HukukCleanupOkOcr",
        log_perf("LogMessage_PerfHukukCleanupOcr", "PERF - Hukuk cleanup OCR", "HukukCleanupOcr", "dt_HukukCleanupBaslangic", lit("0"), f'If(bool_IsListesiGorunurHukukCleanup, {lit("Temizlendi")}, {lit("Basarisiz")})'),
        "hukuk cleanup ocr perf",
    )

    text = insert_before_idref(
        text,
        "LogMessage_BeforeRowClick",
        assign_dt("dt_EvrakAcmaBaslangic", "Assign_EvrakAcmaBaslangic")
        + log_olay("LogMessage_OlayIsListesiDonus", "OLAY - Is listesine donus kontrolu", "IsListesiDonusKontrolu"),
        "evrak acma baslangic",
    )
    text = insert_before_idref(
        text,
        "LogMessage_BeforeYonlendir",
        log_perf("LogMessage_PerfEvrakAcma", "PERF - Evrak acma/tiklama", "EvrakAcma", "dt_EvrakAcmaBaslangic", lit("0"), f'If(bool_SatirGorunur, {lit("EvrakAcildi")}, {lit("SatirGorunurDegil")})'),
        "evrak acma bitis",
    )

    text = insert_before_idref(
        text,
        "NClick_10",
        assign_dt("dt_NotEkleBaslangic", "Assign_NotEkleBaslangic") + log_olay("LogMessage_OlayNotEkleAsamasi", "OLAY - Not Ekle asamasi", "NotEkleAsamasi"),
        "not ekle baslangic",
    )
    text = insert_before_idref(text, "Delay_3", log_perf("LogMessage_PerfNotEkle", "PERF - Not Ekle", "NotEkle", "dt_NotEkleBaslangic", lit("0"), lit("CheckboxTiklandi")), "not ekle bitis")
    text = insert_before_idref(text, "NClick_11", assign_dt("dt_YonlendirBaslangic", "Assign_YonlendirBaslangic"), "yonlendir baslangic")
    text = insert_before_idref(text, "NClick_21", log_olay("LogMessage_OlayPopupEvetEvrak", "OLAY - Popup Evet (evrak)", "PopupEvetAsamasi", "&quot; | Yol=Evrak&quot;"), "popup evet evrak")
    text = insert_before_idref(
        text,
        "LogMessage_SatirGorunurEvrakAtla",
        log_perf("LogMessage_PerfYonlendir", "PERF - Yonlendirme", "Yonlendirme", "dt_YonlendirBaslangic", lit("0"), f'If(String.IsNullOrWhiteSpace(str_HedefKisi), {lit("HedefKisiBos")}, {lit("Tamamlandi")})'),
        "yonlendir bitis",
    )

    text = insert_before_idref(
        text,
        "Sequence_SatirDongusuDevamPTHukukThen",
        assign_str("str_PerfYol", lit("PT"), "Assign_PerfYolPT", "Assign str_PerfYol=PT (perf)")
        + assign_dt("dt_PTHukukBaslangic", "Assign_PTHukukBaslangic")
        + log_olay("LogMessage_OlayPTYolu", "OLAY - PT yolu", "PTYoluKullanildi"),
        "pt hukuk baslangic",
    )
    text = insert_before_idref(
        text,
        "LogMessage_PTHukukDonguDurdu",
        log_perf("LogMessage_PerfPTHukuk", "PERF - PT hukuk arama", "PTHukukArama", "dt_PTHukukBaslangic", lit("0"), esas_guvenli_sonuc()),
        "pt hukuk bitis",
    )
    text = insert_before_idref(text, "TryCatch_HukukKapatPT", assign_dt("dt_HukukCleanupBaslangic", "Assign_HukukCleanupBaslangicPT"), "hukuk cleanup pt baslangic")
    text = insert_after_activity(
        text,
        "LogMessage_HukukCleanupOkPT",
        log_perf("LogMessage_PerfHukukCleanupPT", "PERF - Hukuk cleanup PT", "HukukCleanupPT", "dt_HukukCleanupBaslangic", "int_PTKatipRetrySayisi.ToString + &quot;/&quot; + int_PTKatipMaxRetry.ToString", f'If(bool_IsListesiGorunurHukukCleanup, {lit("Temizlendi")}, {lit("Basarisiz")})'),
        "hukuk cleanup pt perf",
    )

    text = insert_before_idref(text, "Sequence_PTAktarimUI", assign_dt("dt_PTAktarBaslangic", "Assign_PTAktarBaslangic"), "pt aktar baslangic")
    text = insert_before_idref(text, "NClick_PTEvet", log_olay("LogMessage_OlayPopupEvetPT", "OLAY - Popup Evet (PT)", "PopupEvetAsamasi", "&quot; | Yol=PT&quot;"), "popup evet pt")
    text = insert_before_idref(text, "While_PTKatipLabelRetry", assign_dt("dt_PTKatipBaslangic", "Assign_PTKatipBaslangic"), "pt katip while baslangic")
    text = insert_before_idref(text, "Assign_PTKatipRetryInc", assign_dt("dt_PTKatipRetryTurBaslangic", "Assign_PTKatipRetryTurBaslangic"), "pt katip retry tur baslangic")
    text = insert_before_idref(
        text,
        "LogMessage_PTKatipLabelRetryTeshis",
        log_perf(
            "LogMessage_PerfPTKatipRetryTur",
            "PERF - PT katip label retry turu",
            "PTKatipLabelRetryTur",
            "dt_PTKatipRetryTurBaslangic",
            "int_PTKatipRetrySayisi.ToString + &quot;/&quot; + int_PTKatipMaxRetry.ToString",
            f'If(bool_PTKatipLabelEslesme, {lit("LabelEslesti")}, If(String.IsNullOrWhiteSpace(str_PTUiKatipLabel), {lit("LabelOkunamadi")}, {lit("LabelEslesmedi")}))',
        ),
        "pt katip retry tur perf",
    )
    text = insert_before_idref(
        text,
        "LogMessage_PTKatipLabelTeshis",
        log_perf("LogMessage_PerfPTKatipSecim", "PERF - PT katip kisi secimi", "PTKatipKisiSecimi", "dt_PTKatipBaslangic", "int_PTKatipRetrySayisi.ToString + &quot;/&quot; + int_PTKatipMaxRetry.ToString", f'If(bool_PTKatipSonucSecildi, {lit("Secildi")}, {lit("Secilmedi")})'),
        "pt katip secim bitis",
    )
    text = insert_before_idref(
        text,
        "Catch_PTAktarTamam",
        log_perf("LogMessage_PerfPTAktarTamam", "PERF - PT Aktar/Evet/Tamam", "PTAktarEvetTamam", "dt_PTAktarBaslangic", "int_PTKatipRetrySayisi.ToString", f'If(bool_PTKatipSonucSecildi, {lit("Tamamlandi")}, {lit("Atlandi")})'),
        "pt aktar bitis",
    )

    text = insert_before_idref(
        text,
        "LogMessage_RecoveryHukukBasla",
        assign_dt("dt_HukukRecoveryBaslangic", "Assign_HukukRecoveryBaslangic")
        + log_olay("LogMessage_OlayHukukRecoveryBasladi", "OLAY - Hukuk recovery basladi", "HukukRecoveryBasladi", f'&quot; | Deneme=&quot; + (int_SatirDenemeSayisi + 1).ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString'),
        "hukuk recovery baslangic",
    )
    text = insert_before_idref(
        text,
        "LogMessage_RecoveryHukukOk",
        log_olay("LogMessage_OlayHukukRecoveryBitti", "OLAY - Hukuk recovery bitti", "HukukRecoveryBitti", "&quot; | Sonuc=&quot; + bool_RecoveryHukukOk.ToString")
        + log_perf("LogMessage_PerfHukukRecovery", "PERF - Hukuk recovery", "HukukRecovery", "dt_HukukRecoveryBaslangic", "int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString", f'If(bool_RecoveryHukukOk, {lit("Basarili")}, {lit("Basarisiz")})'),
        "hukuk recovery bitis",
    )
    text = insert_after_activity(
        text,
        "LogMessage_SatirSonuPerf",
        log_perf("LogMessage_PerfSatirSonu", "PERF - Satir sonu kontrolu", "SatirSonuKontrolu", "dt_SatirSonuBaslangic", "int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString", f'If(bool_EkranTemizSatirSonu, {lit("Temiz")}, If(bool_RecoveryCalistiSatirSonu, {lit("Recovery")}, {lit("Kirli")}))'),
        "satir sonu perf ek",
    )

    text = insert_before_idref(
        text,
        "If_SatirTamamlanamadiKritik",
        log_perf("LogMessage_PerfSatirToplam", "PERF - Satir toplam", "SatirToplam", "dt_SatirToplamBaslangic", "int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString", f'If(bool_SatirTamamlandi, {lit("Tamamlandi")}, {lit("Tamamlanamadi")})')
        + log_olay("LogMessage_OlaySatirBitti", "OLAY - Satir bitti", "SatirBitti", "&quot; | Tamamlandi=&quot; + bool_SatirTamamlandi.ToString + &quot; | Deneme=&quot; + int_SatirDenemeSayisi.ToString + &quot;/&quot; + int_SatirMaxDeneme.ToString"),
        "satir toplam bitis",
    )

    for idref, asama in [
        ("Assign_EsasNoGuvenliResetDirect", "DirectHukuk"),
        ("Assign_EsasNoGuvenliResetOcr", "OcrHukuk"),
        ("Assign_EsasNoGuvenliResetPT", "PTHukuk"),
    ]:
        text = insert_before_idref(
            text,
            idref,
            log_olay(f"LogMessage_OlayEsasGuvenliDegil_{asama}", f"OLAY - EsasNoGuvenli false ({asama})", "EsasNoGuvenliFalse", f"&quot; | Asama={asama}&quot;", "Warn"),
            f"esas guvenli false {asama}",
        )

    MAIN.write_text(text, encoding="utf-8")
    ET.parse(MAIN)
    raw = MAIN.read_text(encoding="utf-8")
    ids = re.findall(r'sap2010:WorkflowViewState\.IdRef="([^"]+)"', raw)
    dups = [k for k, v in Counter(ids).items() if v > 1]
    if dups:
        raise RuntimeError(f"Duplicate IdRef: {dups}")
    print("XML well-formed: OK")
    print("Duplicate IdRef: OK")
    print("Done.")


if __name__ == "__main__":
    main()
