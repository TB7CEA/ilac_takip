İlaç takip programı kurulum talimatı
Bu program Windows’ta Python ile çalışır. Aşağıdaki adımları sırayla yapın. Her komutu mavi PowerShell penceresine yazıp Enter’a basın.
1. Python kurulu mu bakın
Başlat menüsüne powershell yazıp açın, şu komutu yazın:

python --version


Bir sürüm numarası çıkarsa Python kurulu demektir. Çıkmazsa python.org sitesinden Python’u indirip kurun. Kurarken “Add Python to PATH” kutusunu işaretlemeyi unutmayın.
2. Program dosyasını masaüstüne koyun
Programın dosyası ilac_takip.py adıyla masaüstünde durmalı. İlaçların kaydedildiği ilaclar.json dosyası da program ilk açıldığında aynı klasörde kendiliğinden oluşur.
3. Tepsi simgesi için kütüphaneyi kurun
Saatin yanında küçük bir simge görmek istiyorsanız bu kütüphaneler gerekir. Kurmazsanız program yine çalışır, sadece tepside simge olmaz. Komut:

python -m pip install pystray pillow

Ekranda “Successfully installed” yazarsa kurulum bitmiştir. Burada pip kullanılır, pister değil.
4. Masaüstüne geçin ve programı çalıştırın
Srasıyla şu iki komutu yazın. Birincisi masaüstüne geçer, ikincisi programı açar.

cd Desktop
python ilac_takip.py

Türkçe Windows’ta klasör adı Masaüstü olabilir. cd Desktop hata verirse cd Masaüstü yazın.
5. Tepsi simgesi
Pencere kapatılsa bile program arkada çalışır. Saatin yanındaki gizli simgeler okuna basın, kırmızı yuvarlak simgeyi göreceksiniz. Çift tıklayınca program açılır, sağ tıklayıp Kapat deyince tamamen kapanır.
Sorun olursa
Pencere açılıp hemen kapanıyorsa, çift tıklamayın. Mavi pencerede python ilac_takip.py komutuyla açın, hata ekranda kalır.


Pencere kapatılsa bile program arkada çalışır. Saatin yanındaki gizli simgeler okuna basın, kırmızı yuvarlak simgeyi göreceksiniz. Çift tıklayınca program açılır, sağ tıklayıp Kapat deyince tamamen kapanır.
Sorun olursa
Pencere açılıp hemen kapanıyorsa, çift tıklamayın. Mavi pencerede python ilac_takip.py komutuyla açın, hata ekranda kalır.
