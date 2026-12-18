# Proje Genişletme: Singleton ve Factory Method

Ödev: dört kalıptan ikisini (Singleton, Factory, Command, Adapter) kullanarak projeyi genişletmek. **Seçilen: Singleton ve Factory Method.** Command ve Adapter projede zaten kullanıldığı için genişleme yeni kalıplarla yapılmıştır.

## 1. Eklenen özellikler

- **Olay günlüğü ve alarm geçmişi (Singleton):** Hub, komut yöneticisi ve sahneler her komutu, geri almayı, mod değişimini, sahne etkinleştirmeyi ve alarmı tek bir günlüğe kaydeder. `home.event_history("ALARM")` ile alarm geçmişi sorgulanır. Kod: `akilli_ev/event_log.py`
- **Sahne yaratıcıları ve yeni "sabah" sahnesi (Factory Method):** "film" ve "uyku" sahneleri Facade'daki metotlardan ayrı sınıflara taşındı. Yeni "sabah" sahnesi eklendi (tüm ışıklar %60, 22 °C) ve kullanıcı kendi sahnesini `register_scene` ile ekleyebilir. Kod: `akilli_ev/scenes.py`

## 2. Neden bu iki kalıp

**Singleton:** Günlük sistem genelinde tek olmalıdır. Her bileşen kendi günlüğünü tutsaydı kayıtlar parçalanır, zaman sırası bozulur ve alarm geçmişi tek yerden sorgulanamazdı. Tek örnek kuralını sınıfın kendisi garanti eder (`EventLog.instance()` ya da `EventLog()` aynı nesneyi döndürür). İlk oluşturma çift denetimli kilitleme ile eşzamanlı erişimde de tek örnek üretir.

**Factory Method:** Sahneler Facade içindeydi, her yeni sahne Facade'ı değiştirmeyi gerektiriyordu. `SceneCreator.create_scene()` fabrika metodunu alt sınıflara bırakır; ortak akış (günlüğe yaz, çalıştır) `activate()` içinde kalır. Her etkinleştirmede yeni komut nesnesi üretildiği için aynı sahne iki kez çalıştırılıp geri alınabilir.

## 3. Benzer kalıplardan ayrımı

**Singleton**
- Global değişken: tek örnek garantisi ve kontrollü, tembel oluşturma yoktur.
- Modül düzeyinde nesne: tek örneği sağlar ama sınıfın başka örneğinin oluşturulmasını engellemez.
- Monostate/Borg: çok sayıda nesne aynı durumu paylaşır; burada tek nesne istenir.
- Bağımlılık enjeksiyonuyla paylaşılan nesne: tek örnek kuralı sınıfta değil, nesnenin oluşturulduğu yerdedir.
- Bedeli: gizli bağımlılık oluşturur ve testler arasında durum taşır; testler her başlangıçta `clear()` çağırır.

**Factory Method**
- Abstract Factory: projede zaten var (`DeviceFactory`); birbiriyle ilişkili ürün ailesini (ışık + termostat) kompozisyonla üretir. Burada tek ürün (`Command`) kalıtımla üretilir.
- Simple/static factory: if/else ya da sözlükle tek sınıfta üretir; yeni sahne mevcut kodu değiştirir (Açık-Kapalı ihlali), alt sınıflama yoktur.
- Builder: karmaşık bir nesneyi adım adım kurar; sahne tek adımda üretilir.
- Prototype: var olan nesneyi kopyalar.
- Template Method: `activate()` iskeleti sabitler ve bir adımı alt sınıfa bırakır; yapı benzerdir, ancak odak nesne oluşturma olduğu için Factory Method'dur.

## 4. Doğrulama

Genişleme 26 yeni test ile doğrulanmıştır (toplam 84 test, GitHub Actions'ta çalışır): `tests/test_event_log.py` ve `tests/test_scenes.py`. Örnek: `python -m examples.yeni_sahne_ornegi`
