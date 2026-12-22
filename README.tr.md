# FM Tactics Lab

[English](README.md) | [Türkçe](README.tr.md)

Football Manager 27 taktikleri için bir Claude **Skill**'i ve yerel bir **MCP sunucusu**. Takım temasını ("hızlı kanatlı underdog", "dominant favori" gibi) ve kısa bir kadro profilini verirsin; formasyon, anlayış, takım talimatları ve rollerle taktik varyasyonları önerir. Öneriler, topluluk test sonuçlarının güvenilirliğe göre düzeltilmiş haline göre sıralanır. Türkiye Süper Ligi akılda tutularak yapıldı ama hiçbir yeri tek bir lige bağlı değil.

Amaç "en iyi taktiği" bulmak değil. Amaç, iyi gerekçelendirilmiş birkaç aday sunmak, her birinin arkasındaki kanıtın ne kadar sağlam olduğunu söylemek ve kendi sonuçlarının konuyu çözebilmesi için bir test planı vermek.

## Repoda ne var

| Klasör | Nedir | Nerede çalışır |
|---|---|---|
| `skill/fm-tactics-lab` | Skill: FM27 mekanik notları, formasyon ve rol bilgisi, takım temaları, değerlendirme yöntemi, çıktı şablonu | Claude.ai (skill olarak yüklenir) |
| `mcp/` | MCP sunucusu (Python, FastMCP): topluluk taktik metadata'sını toplar, puanlar, varyasyon üretir, kendi test kaydını tutar | Claude Desktop (bilgisayarında çalışır) |
| `scripts/install_claude_config.py` | MCP sunucusunu Claude Desktop ayar dosyasına ekler | Bilgisayarın |

İki parça birlikte çalışır ama birbirinden bağımsızdır. Skill tek başına yöntemi ve şablona dayalı öneriler verir. MCP sunucusunu eklersen öneriler topluluk verisi ve kendi geçmişinle tartılır.

## Nasıl çalışır

1. **Bağlam.** Takımını, temayı ve kadroyu anlatırsın (orta saha yaratıcılığı, presleme kapasitesi, kanat kalitesi, wing-back kalitesi, stoper hızı, forvet ikilisi; her biri 1 ile 5 arası).
2. **Kanıt.** MCP sunucusu, herkese açık topluluk sayfalarından toplanan taktik metadata'sını tutar. Ham galibiyet oranı yanıltıcı olduğu için sonuçlar düzeltilir: küçük örneklemler ortalamaya çekilir, eski maç motoru yamalarının sonuçları daha az sayılır ve sonuçlar, o güçteki bir takımdan beklenenle kıyaslanır.
3. **Varyasyonlar.** Dokuz formasyon şablonu (4-3-3, 4-2-3-1, 3-4-2-1, 3-4-3, 3-4-1-2, 4-4-2, 4-2-2-2, 4-2-4, 3-3-3-1); tema uyumu (%50), kadro uyumu (%30) ve topluluk kanıtına (%20, güven düşükse azaltılır) göre sıralanır. Her biri hücum ve savunma dizilişi, talimatlar, roller, riskler ve Temkinli / Temel / Agresif ayarlarıyla gelir.
4. **Test ve kayıt.** Aynı anda tek değişkeni 30+ maç test eder, sonucu `log_my_test` ile kaydedersin. Zamanla elindeki en güvenilir veri bu olur.

## Kurulum

### 1. Skill (Claude.ai)

```bash
cd skill
zip -r fm-tactics-lab-skill.zip fm-tactics-lab
```

Windows'ta `fm-tactics-lab` klasörüne sağ tıklayıp "ZIP dosyasına sıkıştır" seçebilirsin. Zip'in içinde `fm-tactics-lab` klasörünün kendisi olmalı, `SKILL.md` onun içinde durmalı.

Sonra Claude.ai'da **Settings > Capabilities > Skills** bölümünden zip'i yükle. (Menü adları sürümler arasında değişebilir; Türkçe arayüzde karşılığını ara.)

### 2. MCP sunucusu (Claude Desktop)

Gereksinimler: Python 3.10 veya üstü ve Claude Desktop.

**macOS / Linux**

```bash
git clone https://github.com/odrdgi-create/fm-tactics-lab.git
cd fm-tactics-lab/mcp
python3 -m venv .venv
.venv/bin/pip install -e .
cd ..
python3 scripts/install_claude_config.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/odrdgi-create/fm-tactics-lab.git
cd fm-tactics-lab\mcp
python -m venv .venv
.venv\Scripts\pip install -e .
cd ..
python scripts\install_claude_config.py
```

Son komut sunucuyu `claude_desktop_config.json` dosyasına ekler. Diğer sunucularını korur, önce yedek alır ve geçerli JSON olmayan bir dosyaya dokunmaz. Veritabanının nerede duracağını `--data-dir` ile seçebilirsin; varsayılan, repodaki `data` klasörüdür.

Sonra Claude Desktop'tan **tamamen çık** (macOS'ta Cmd+Q, Windows'ta sistem tepsisinden çıkış) ve yeniden aç. Sunucu `fm-tactics-lab` adıyla görünür.

Ayarı elle düzenlemek istersen `mcpServers` altına şunu ekle (yolları düzelt):

```json
"fm-tactics-lab": {
  "command": "/yol/fm-tactics-lab/mcp/.venv/bin/python",
  "args": ["-m", "fm_tactics_mcp.server"],
  "env": { "FM_TACTICS_HOME": "/yol/fm-tactics-lab/data" }
}
```

Windows'ta `...\\mcp\\.venv\\Scripts\\python.exe` kullan ve ters eğik çizgileri ikiletmeyi unutma.

### 3. İlk çalıştırma

Claude'a şunu yaz:

> Kaynakları önce dry_run ile senkronize et.

Her kaynak için kayıt sayısını görmelisin. Sonra dry_run olmadan (örneğin `max_pages` 2) tekrar çalıştırıp veriyi kaydet. Ardından:

> Trabzonspor, wing-back'lerim zayıf ama iki iyi forvetim var. 4 taktik varyasyonu öner.

## MCP araçları

| Araç | Ne yapar |
|---|---|
| `sync_sources` | Dört topluluk sitesinden taktik metadata'sı toplar (yavaş, robots.txt'e uyar) |
| `ingest_tactic`, `import_csv` | Elle veya CSV ile kayıt ekler (bir site değişirse yedek yol) |
| `search_tactics` | Formasyon, kulüp, lig, minimum maça göre arar; güvenilirlik düzeltmesiyle sıralar |
| `meta_snapshot` | Mevcut meta: formasyon çifti, hücum dizilişi veya aile (3 / 4 / 5'li savunma) bazında |
| `compare_formations` | İki formasyonu kanıt düzeyiyle karşılaştırır |
| `suggest_variations` | Tema + kadro profilinden sıralı taktik varyasyonları üretir |
| `log_my_test`, `my_results` | Kendi test geçmişin |
| `add_patch` | Yeni maç motoru yamasını ekler; eski verinin ağırlığı otomatik düşer |
| `list_themes` | Temaları ve kadro eksenlerini listeler |

Temalar: `dominant_favorite`, `strong_challenger`, `mid_table_balanced`, `underdog_counter`, `relegation_survival`.

## Güncel tutmak

Taktik metası maç motoru yamasına bağlıdır. Yeni yamadan sonra `add_patch` çalıştır, ardından `sync_sources`'ı tekrarla. Skill yavaş değişen bilgiyi (mekanikler, yöntem), MCP veritabanı hızlı değişeni (şu an neyin iyi çalıştığını) taşır.

## Sınırlar, lütfen oku

- **Süper Lig kanıtı ince.** Topluluk verisinin çoğu genel FM27 verisi. Süper Lig katmanı bir köprü (kulüp teması, takım gücü) ve çıktıda varsayım olarak etiketlenir. Gerçek Süper Lig kanıtı, kaydettiğin kendi testlerindir.
- **Puanlama sabitleri başlangıç varsayımıdır.** Kulüp seviyesine göre maç başı beklenen puan (elit 2.30, üst 1.90, orta 1.50, alt 1.10) ve ortalamaya çekme gücü varsayılan değerlerdir. Verin biriktikçe `mcp/fm_tactics_mcp/scoring.py` içinden ayarla.
- **Bazı kaynak verileri kullanıcı beyanıdır.** sortitoutsi'de galibiyet/beraberlik/mağlubiyet, galibiyet yüzdesi ve maç başı puandan yeniden hesaplandığı için yaklaşıktır. theFMU sonuçları kullanıcı beyanıdır. fmscout liste sayfalarında sonuç istatistiği yoktur. ffscout kayıtları gerçek menajer tarzı taktiklerdir, maç testi değildir.
- **Ayrıştırıcılar sayfa yapısına bağlıdır.** Bir kaynak 0 kayıt dönerse site muhtemelen değişmiştir; rapor bunu söyler ve `ingest_tactic` / `import_csv` yine çalışır.
- **Rol ve talimat adları** topluluk kaynaklarından gelir, oyun içi adlardan farklı olabilir. Oyunda doğrula.
- `skill/fm-tactics-lab/references/superlig_themes.md` içindeki kulüp-tema eşlemesi başlangıç tahminidir, gerçek kadrolar hakkında bir iddia değildir.

## Kaynakların sorumlu kullanımı

Sunucu yalnızca herkese açık liste sayfalarını okur, sayfa istekleri arasında bekler, `robots.txt`'e uyar ve yalnızca metadata ile orijinal sayfaya bağlantıları saklar; taktik dosyalarını veya sayfa içeriğini asla. Lütfen böyle kalsın ve bu davranışı değiştirmeden önce her sitenin kullanım şartlarını kontrol et. Bu repo kazınmış veri içermez.

## Geliştirme

```bash
cd mcp
python3 -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest tests
```

Katkılara açığız; özellikle bir site değişince ayrıştırıcı düzeltmeleri, daha iyi baz değerler ve yeni tema şablonları.

## Yasal uyarı

Bağımsız bir hayran projesidir. Sports Interactive, SEGA veya Football Manager ile bağlantılı değildir ve onlar tarafından onaylanmamıştır. Football Manager, ilgili sahiplerinin ticari markasıdır.

## Lisans

MIT. Bkz. [LICENSE](LICENSE).
