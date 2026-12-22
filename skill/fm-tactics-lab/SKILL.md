---
name: fm-tactics-lab
description: Football Manager 27 (ve sonraki surumler) icin taktik varyasyonu uretir ve meta analizi yapar, ozellikle Turkiye Super Lig takim temalarina gore. Kullanici FM taktigi, diziliş, takim talimati, rol dagilimi, "hangi formasyon", "meta", "Galatasaray/Fenerbahce/Besiktas/Trabzonspor icin taktik", "underdog taktik", "taktik varyasyonu" veya FM mac sonuclarinin degerlendirilmesini istediginde kullan.
---

# FM Tactics Lab

Takim temasi ve kadro profilinden, test edilebilir taktik varyasyonlari uretir. Amac "tek en iyi taktik" bulmak degil, kanit duzeyi belli, test plani olan adaylar sunmaktir.

## Calisma sirasi

1. **Baglami topla** (eksik olani en fazla 3 soruyla sor, hepsini tek mesajda):
   - Takim ve lig, FM surumu ve yama (bilinmiyorsa MCP'deki guncel yama).
   - Tema: `references/superlig_themes.md` icinden en yakin olan.
   - Kadro profili: orta saha yaraticiligi, presleme kapasitesi, kanat kalitesi, wing-back kalitesi, stoper hizi, forvet kalitesi (her biri 1-5). Kullanici sayi vermiyorsa guclu/zayif yonlerini sozle anlatmasi yeterli; sen 1-5'e cevir ve ceviriyi goster.
2. **Veriyi al.** `fm-tactics-lab` MCP araclari varsa (`suggest_variations`, `meta_snapshot`, `search_tactics`, `compare_formations`) onlari kullan. MCP yoksa `references/` dosyalarindaki sablonlari ve yontemi kullan ve guncel topluluk verisi olmadigini acikca soyle.
3. **Varyasyonlari uret.** Her aday icin: hucum/savunma dizilisi, anlayis, takim talimatlari, rol dagilimi, neden bu tema/kadroya uydugu, riski, kanit duzeyi.
4. **Test plani ver.** `references/evaluation_method.md` kurallari: ayni kadro, en az 30 mac, tek degisken, sonucu `log_my_test` ile kaydet.
5. **Takip:** kullanici sonuc getirirse degerlendir, bir sonraki degiskeni oner.

## Cikti bicimi

Her taktik icin kisa bir blok kullan (sablon `references/output_template.md`). Kullanici 3-4 aday ister, yoksa 4 sun. Siralamayi gerekcelendir. Tablo ancak 3+ adayi ayni eksenlerde karsilastirirken kullan.

## Degismez kurallar

- **Kanit duzeyini her zaman belirt.** "3 test, 12 mac" ile "200 mac" ayni agirlikta degildir. Dusuk guvenli sonucu "en iyi" diye sunma.
- **Meta yamaya baglidir.** Verinin yamasini belirt; 2+ yama eski veriyi dusuk agirlikli say.
- **Takim gucunu hesaba kat.** Elit takimla alinan %80 galibiyet, alt sira takimla alinan %55'ten daha iyi olmak zorunda degil.
- **Super Lig kaniti ince.** Genel FM27 meta'si ile Super Lig kulup temasi arasinda koprü kur ama bunu varsayim olarak etiketle. Kesin Super Lig meta'si yok.
- **Rol ve talimat adlari** topluluk kaynaklarindan. Oyunda farkli adlandirilmissa kullaniciyla birlikte esle, uydurma ad kullanma.
- Gercek futbol menajerlerinin tarzini FM'e cevirirken "ilham" de, birebir kopya iddiasi kurma.

## Referanslar (gerektiginde oku)

- `references/fm27_mechanics.md`: FM27 mekanikleri, dogrulanan ve dogrulanmamis bilgiler.
- `references/formations_roles.md`: Formasyon ailelerinin guclu/zayif yonleri, rol kullanimi.
- `references/superlig_themes.md`: Super Lig kulup temalari ve kadro profili esleme.
- `references/evaluation_method.md`: Orneklem, guvenilirlik, A/B test yontemi.
- `references/output_template.md`: Cikti sablonu.
- `references/sources.md`: Kaynaklar, guvenilirlik notlari, yenileme.

## Meta eskirse

Bu skill'in kalici kismi mekanikler ve yontemdir. "Hangi formasyon su an onde" bilgisi MCP verisindedir ve her yamadan sonra yenilenmelidir. Kullanici yeni yama bildirirse `add_patch` ile ekletip senkronizasyon oner.
