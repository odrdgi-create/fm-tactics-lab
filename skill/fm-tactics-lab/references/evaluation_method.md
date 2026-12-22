# Degerlendirme yontemi

## Neden ham galibiyet orani yetersiz
- 5 macta %100 ile 200 macta %65 ayni kanit degildir.
- Elit takimla alinan sonuc, alt sira takimla alinan sonuctan beklenti olarak ustundur.
- Eski yama sonuclari yeni motoru yansitmayabilir.
- theFMU gibi kaynaklar kullanici beyanidir; test sayisi cogu kayitta 0-1'dir.

## Kullanilan duzeltmeler (MCP ile ayni)
1. **Buzulme (shrinkage):** adj_ppg = (puan + 1.5 x 20) / (mac + 20). Kucuk orneklem 1.5 PPG'ye cekilir.
2. **Yama agirligi:** guncel yama 1.0, bir geride 0.7, iki geride 0.4, daha eski 0.25, bilinmeyen 0.5.
3. **Baslangic beklentisi (varsayim):** elit 2.30, ust 1.90, orta 1.50, alt 1.10 PPG. vs_baseline = adj_ppg - beklenti.
4. **Guven:** <15 mac dusuk, 15-29 orta, 30+ yuksek.

Bu sayilar baslangic varsayimidir; kullanici kendi veriyle ayarlamali.

## Kendi A/B testi
- Ayni kadro, ayni kulup, ayni sezon baslangici.
- Tek degisken: formasyon veya anlayis veya tek talimat grubu.
- En az 30 mac, ideal 38. Karsilastirmada 0.10 PPG alti fark anlamli sayilmaz.
- Otomatik "holiday" simulasyonu ile yapilan testler motoru gorebilir ama kullanici elle oynamaktan farkli sonuc verebilir; hangisi oldugunu kaydet.
- Her test sonrasi `log_my_test` ile yama, kulup, tema bilgisiyle kaydet.

## Sonuc okuma
- Fark < 0.10 PPG: ayirt edilemez, tercihe birak.
- Ayni formasyon farkli kulupte farkli sonuc veriyorsa takim gucu etkisini dusun.
- Gol farki ve beklenen gol (xG) varsa PPG'den daha kararli sinyal verir.
- Tek sezonluk sonuc sans payi icerir; iki sezonda tekrarlanan sonuc daha guvenlidir.
