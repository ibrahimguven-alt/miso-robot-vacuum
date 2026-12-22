# Miso

**Q-learning ve genişlik öncelikli aramayla çalışan robot süpürge simülasyonu**

[Tarayıcıda dene](https://ibrahimguven-alt.github.io/miso-robot-vacuum/Miso.html) · [Çevrimdışı sürüm](Miso.html)

Miso dört komşusunu algılayarak evin haritasını çıkarır. Her turda zemin yeniden kirlenir, harita ve öğrenilen Q değerleri korunur. Python 16 turu önceden hesaplar. Tarayıcıdaki oynatıcı adımları, seçim öncesindeki Q değerlerini, çarpmaları ve puanları gösterir.

## Deney

1. Depoyu indirip `Miso.html` dosyasını açın. İsterseniz Python 3.8+ ile `python main.py` komutunu çalıştırın. Ek paket gerekmez. `oyun.html` oynatıcı şablonudur.
2. Zaman çizgisini sürükleyerek robotun bir sonraki hareketini inceleyin. Boşluk oynatır veya duraklatır. Sağ ok tek adım ilerletir.
3. İlk ve son turu karşılaştırın. Kayıtlı örnekte aynı 253 kare temizlenip istasyona dönülürken ilk tur 471, son tur 388 adım sürdü. En kısa tur 387 adım ile sekizinci turdu.

## Karar mekanizması

Q-learning yerel yön seçimini öğrenir. Yeni kare +10, tekrar −1 ve çarpma −5 puandır. Yakında kir kalmazsa veya dört verimsiz hareketten sonra BFS, bilinen haritada en yakın kirli kareyi arar. İstasyona dönüş de BFS ile yapılır. Öğrenme hızı 0,6 ve indirim katsayısı 0,9'dur.

Harita bilgisi ve keşif olasılığı da değiştiği için adım farkını yalnızca Q-learning'e bağlayamayız. Her yeni turun iyileşmesi garanti edilmez. Kodda başlangıç değerini değiştirerek yeni bir deney üretebilirsiniz.

İbrahim Güven · [Portfolyo](https://ibrahimguven.vercel.app/)
