import os
import tempfile

os.environ["FM_TACTICS_HOME"] = tempfile.mkdtemp()

from fm_tactics_mcp import db, library, parsing, patches, scoring, server  # noqa: E402


def test_formation_normalization():
    assert parsing.normalize_formation("3-4-3-0") == "3-4-3"
    assert parsing.normalize_formation("4-2-3-1") == "4-2-3-1"
    assert parsing.normalize_formation("4-4-3") is None  # toplam 11
    assert parsing.find_formations("3-4-2-1 DM / 5-4-1 DM (in possession)") == ["3-4-2-1", "5-4-1"]
    assert parsing.formation_family("5-4-1") == "back5"


def test_patch_dating():
    assert patches.patch_for_date("2026-11-12") == "27.0.1"
    assert patches.patch_for_date("2026-12-10") == "27.2.0"
    assert patches.patch_distance("27.0.1", "27.2.0") == 2


def test_shrinkage_penalises_tiny_samples():
    tiny = scoring.shrunk_ppg(5, 0, 0)          # 5 macta %100
    solid = scoring.shrunk_ppg(130, 40, 30)     # 200 mac
    assert tiny < 2.0          # 3.0'a gitmez
    assert solid > tiny - 0.2  # buyuk orneklem en az yakin
    assert scoring.confidence(5) == "low" and scoring.confidence(40) == "high"


def test_estimate_wdl():
    w, d, l = scoring.estimate_wdl(38, 74, 2.34)
    assert w + d + l == 38 and w == 28


def test_thefmu_parser():
    html = """
    <ul><li class="card"><a href="/files/file/299-dengeli-hucum/">Dengeli Hücum | 4-3-3 | FM27 Trabzonspor Taktiği</a>
    <div>6.124 705 1 test 1 üye test etti · topluluk galibiyet %38
    Topa Sahipken Diziliş 4-3-3 DOS Geniş
    Top Rakipteyken Diziliş 4-1-4-1 DOS
    Oynanan maç 59 Atılan gol 156 Galibiyet 52 Beraberlik 6 Yenilgi 1
    Partner Site 0 FM Sürümü FM27</div></li></ul>"""
    recs = parsing.parse_thefmu(html)
    assert len(recs) == 1
    r = recs[0]
    assert (r["ip_formation"], r["oop_formation"]) == ("4-3-3", "4-1-4-1")
    assert (r["wins"], r["draws"], r["losses"], r["played"]) == (52, 6, 1, 59)
    assert r["club"] == "Trabzonspor" and r["league"] == "Süper Lig"


def test_thefmu_parser_empty_image_anchor_first():
    """Canli sitedeki yapi: metni bos gorsel baglantisi once, baslikli baglanti sonra."""
    html = """<div class="card"><a href="/files/file/342-yuksek-tempo/"></a><img src="x.png">
    <a href="/files/file/342-yuksek-tempo/">4-3-3 | Yüksek Tempo Hızlı Gol</a>
    <p>390 32 Henüz test yok Topa Sahipken Diziliş 4-3-3 DOS Geniş Top Rakipteyken Diziliş 4-3-3 DOS Geniş
    Oynanan maç 53 Atılan gol 96 Galibiyet 36 Beraberlik 8 Yenilgi 9 Partner Site 0 FM Sürümü FM27</p></div>
    <div class="card"><a href="/files/file/343-basliksiz/"></a>
    <p>Topa Sahipken Diziliş 3-4-3-0 Top Rakipteyken Diziliş 5-2-3-0 Oynanan maç 10 Atılan gol 20
    Galibiyet 6 Beraberlik 2 Yenilgi 2 Partner Site 0 FM Sürümü FM27</p></div>"""
    recs = parsing.parse_thefmu(html)
    assert len(recs) == 2
    assert recs[0]["title"].startswith("4-3-3 | Yüksek Tempo")
    assert recs[1]["title"] == "basliksiz"  # baslik yoksa adres govdesinden uretilir
    assert recs[1]["ip_formation"] == "3-4-3" and recs[1]["oop_formation"] == "5-2-3"


def test_sortitoutsi_parser():
    html = """<table><tr><td><a href="/content/78697/4231-solid-67win">4231 Solid</a><br>By
    <a href="/user/profile/233766">pittaln</a> 910 Downloads</td><td>1</td><td>68% (68% Win Percentage)</td>
    <td>2.2 (Average 2.2 Points Per Game)</td><td>2.05 (x)</td><td>0.84 (x)</td><td>1.21 (x)</td><td>134</td><td>dl</td></tr></table>"""
    r = parsing.parse_sortitoutsi(html)[0]
    assert r["played"] == 134 and r["author"] == "pittaln" and r["wins"] + r["draws"] + r["losses"] == 134


def test_db_and_tools_roundtrip():
    server.ingest_tactic("A 3-4-2-1", "3-4-2-1", "5-4-1", club_level="upper", played=38, wins=24, draws=8, losses=6)
    server.ingest_tactic("B 4-3-3", "4-3-3", "4-1-4-1", club_level="upper", played=38, wins=20, draws=9, losses=9)
    server.ingest_tactic("Tiny", "4-4-2", "4-4-2", played=3, wins=3, draws=0, losses=0)
    res = server.search_tactics(formation="back3", min_games=10)
    assert res and res[0]["title"] == "A 3-4-2-1"
    snap = server.meta_snapshot(group_by="family")
    assert any(g["group"] == "back3" for g in snap["groups"])
    cmp = server.compare_formations("3-4-2-1", "4-3-3")
    assert "3-4-2-1" in cmp["verdict"]
    assert server.ingest_tactic("bad", "4-4-3")["error"]


def test_variations_and_logging():
    out = server.suggest_variations("underdog_counter", {"press": 2, "striker_pair": 3, "cb_pace": 2, "wingback_quality": 2}, n=3)
    assert len(out["variations"]) == 3
    assert all("dials" in v for v in out["variations"])
    assert server.suggest_variations("nope")["error"]
    r = server.log_my_test("Test1", 38, 20, 10, 8, ip_formation="3-4-2-1", oop_formation="5-4-1", theme="underdog_counter")
    assert r["saved_id"] and r["confidence"] == "high"
    assert server.log_my_test("x", 10, 5, 5, 5)["error"]
    again = server.suggest_variations("underdog_counter")
    assert again["my_tests_for_theme"][0]["tactic"] == "Test1"


def test_csv_import():
    csv_text = "title,ip_formation,oop_formation,played,wins,draws,losses,club_level\nCSV A,4-2-3-1,4-4-2,30,18,6,6,mid\n,4-3-3,,1,1,0,0,\n"
    r = server.import_csv(csv_text)
    assert r["saved"] == 1 and r["skipped_rows"] == [3]
