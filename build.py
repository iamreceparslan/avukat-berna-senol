#!/usr/bin/env python3
"""Çalışma alanı sayfalarını üretir.

Kullanım:  python3 build.py
İçerik değişikliklerini bu dosyadaki AREAS listesinde yapın; ardından komutu
çalıştırın. calisma-alanlari/*.html ve sitemap.xml yeniden oluşturulur.
"""
import json
import os
import html
from datetime import date

# Alan adı alınınca yalnızca bu satırı (ve index.html / robots.txt içindeki adresi) değiştirin.
SITE = "https://iamreceparslan.github.io/avukat-berna-senol"
PHONE = "905074961389"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "calisma-alanlari")

# ---------- Ortak kaynaklar (istatistik dipnotları) ----------
SRC = {
    "tuik": ("TÜİK, Evlenme ve Boşanma İstatistikleri 2025 (24.02.2026)", "https://data.tuik.gov.tr"),
    "adalet": ("Adalet Bakanlığı, Adalet İstatistikleri 2025", "https://adlisicil.adalet.gov.tr/Resimler/SayfaDokuman/202604060901356772025Adalet%C4%B0statistikleriKitab%C4%B1.pdf"),
    "oksijen": ("Gazete Oksijen, “Yargının yükü istinafa kaydı” (Adalet Bakanlığı verileri)", "https://gazeteoksijen.com/turkiye/yarginin-yuku-istinafa-kaydi-sureler-bes-katina-cikti-298558"),
    "bianet": ("Bianet, “Yargının 2025 tablosu” (Adalet İstatistikleri 2025)", "https://bianet.org/haber/yarginin-2025-tablosu-turkiye-de-16-milyon-supheli-var-318656"),
    "dayanak": ("Dayanak, 9,9 milyon Yargıtay kararı analizi", "https://haber20denizli.com/haber/denizli-merkezli-dayanak-99-milyon-yargitay-kararinin-sayimini-herkese-acti-01M8Y5RRFRY4SW71TV5S2K83GP"),
}

YARGITAY_HUKUK = {"value": "185 gün", "label": "Yargıtay hukuk dairelerinde ortalama görülme süresi (2025)", "src": "oksijen"}
BOZMA_HUKUK = {"value": "%22,2", "label": "Yargıtay hukuk dairelerinde bozma oranı (2025)", "src": "dayanak"}
BAM_HUKUK = {"value": "371 gün", "label": "Bölge adliye (istinaf) hukuk dairelerinde ortalama süre", "src": "oksijen"}

AREAS = [
    {
        "slug": "bosanma-ve-aile-hukuku",
        "short": "Aile Hukuku & Boşanma",
        "title": "Ankara Boşanma Avukatı – Anlaşmalı ve Çekişmeli Boşanma",
        "h1": "Boşanma ve Aile Hukuku",
        "desc": "Ankara Kızılay'da anlaşmalı ve çekişmeli boşanma, velayet, nafaka, mal rejiminin tasfiyesi ve 6284 sayılı Kanun tedbirleri hakkında hukuki bilgilendirme ve ön değerlendirme.",
        "lead": "Anlaşmalı veya çekişmeli boşanma, velayet, nafaka ve mal rejiminin tasfiyesi konularında; güncel istatistikleri, kaçırılmaması gereken hak düşürücü süreleri ve hazırlamanız gereken belgeleri aşağıda inceleyebilirsiniz.",
        "stats": [
            {"value": "193.793", "label": "2025'te Türkiye'de boşanan çift sayısı", "src": "tuik"},
            {"value": "%34", "label": "Boşanmaların evliliğin ilk 5 yılında gerçekleşme oranı", "src": "tuik"},
            {"value": "%74,6", "label": "Velayetin anneye verilme oranı (2025)", "src": "tuik"},
            YARGITAY_HUKUK,
        ],
        "deadlines": [
            ("Zina nedeniyle dava", "Öğrenmeden 6 ay, her halde 5 yıl (TMK 161)"),
            ("Hayata kast / pek kötü muamele", "Öğrenmeden 6 ay, her halde 5 yıl (TMK 162)"),
            ("Terk nedeniyle dava", "En az 4 ay ayrılık + ihtardan sonra 2 ay (TMK 164)"),
            ("Maddi-manevi tazminat ve yoksulluk nafakası (ayrı dava)", "Boşanmanın kesinleşmesinden itibaren 1 yıl (TMK 178)"),
            ("Mal rejiminin tasfiyesi", "Kesinleşmeden itibaren 10 yıl (TBK 146)"),
            ("İstinaf ve temyiz başvurusu", "Gerekçeli kararın tebliğinden itibaren 2 hafta (HMK 345, 361)"),
        ],
        "docs": [
            "Nüfus kayıt örneği ve kimlik",
            "Evlilik cüzdanı",
            "Mesaj, e-posta, fotoğraf gibi deliller",
            "Tanık listesi",
            "Gelir belgeleri (bordro, vergi levhası)",
            "Tapu, araç ve banka kayıtları",
        ],
        "situations": [
            "Anlaşmalı boşanmak istiyorum",
            "Çekişmeli boşanma davası açmak istiyorum",
            "Eşim bana boşanma davası açtı",
            "Velayet veya nafaka düzenlemesi istiyorum",
            "Mal paylaşımı (katılma alacağı) talebim var",
        ],
        "stages": [
            "Henüz başvuru yapılmadı, ön hazırlık aşamasındayım",
            "Dava açıldı veya bana dava dilekçesi tebliğ edildi",
            "Aile Mahkemesi kararı çıktı (istinaf aşaması)",
            "Dosya Yargıtay aşamasında",
        ],
        "urgencies": [
            ("Dava dilekçesi / tebligat aldım, cevap sürem işliyor", True),
            ("Koruma kararı (6284) veya acil tedbir gerekiyor", True),
            ("Bu hafta içinde ön görüşme yapmak istiyorum", False),
            ("Bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. evlilik süresi, müşterek çocuk durumu, varsa tebligat tarihi",
        "faq": [
            ("Anlaşmalı boşanma için evliliğin ne kadar sürmüş olması gerekir?", "Evliliğin en az bir yıl sürmüş olması gerekir (TMK 166/3). Bu süre dolmamışsa ancak çekişmeli boşanma yoluna gidilebilir."),
            ("Anlaşmalı boşanma protokolünde hangi konular yer almalıdır?", "Velayet, çocukla kişisel ilişki, iştirak ve yoksulluk nafakası, maddi-manevi tazminat ile mal paylaşımı konularının açık ve tereddütsüz biçimde düzenlenmesi gerekir."),
            ("Mal rejiminin tasfiyesi davası ne zaman açılabilir?", "Mal paylaşımı boşanma davasıyla birlikte talep edilebileceği gibi boşanma kararının kesinleşmesinden itibaren 10 yıl içinde ayrı bir dava olarak da açılabilir."),
        ],
    },
    {
        "slug": "ceza-hukuku",
        "short": "Ceza Hukuku",
        "title": "Ankara Ceza Avukatı – İfade, Müdafilik ve Kritik Süreler",
        "h1": "Ceza Hukuku",
        "desc": "Ankara'da şüpheli/sanık müdafiliği, katılan (mağdur) vekilliği, tutukluluk itirazı, KYOK itirazı ve kanun yolları hakkında kritik süreler ve ön değerlendirme.",
        "lead": "Şüpheli, sanık veya mağdur (katılan) olarak karşılaşılan ceza hukuku uyuşmazlıklarında; kaçırılmaması gereken itiraz sürelerini, resmi verileri ve görüşme öncesi gerekli belgeleri inceleyebilirsiniz.",
        "stats": [
            {"value": "248 gün", "label": "İlk derece ceza mahkemelerinde ortalama görülme süresi (2025)", "src": "bianet"},
            {"value": "245 gün", "label": "Bölge adliye ceza dairelerinde ortalama süre (2025)", "src": "bianet"},
            {"value": "628 gün", "label": "Yargıtay ceza dairelerinde ortalama görülme süresi (2025)", "src": "oksijen"},
            {"value": "2 hafta", "label": "İstinaf ve temyiz başvuru süresi (7499 sayılı Kanun ile)", "src": None},
        ],
        "deadlines": [
            ("Şikâyete bağlı suçlarda şikâyet", "Fail ve fiili öğrenmeden itibaren 6 ay (TCK 73)"),
            ("Tutuklama / adli kontrole itiraz", "7 gün (CMK 268)"),
            ("KYOK kararına itiraz", "Tebliğden itibaren 15 gün (CMK 173)"),
            ("İstinaf başvurusu", "Gerekçeli kararın tebliğinden 2 hafta (CMK 273)"),
            ("Temyiz başvurusu", "Tebliğden 2 hafta (CMK 291)"),
            ("AYM bireysel başvuru", "Kanun yolunun tüketilmesinden 30 gün"),
        ],
        "docs": [
            "Çağrı kâğıdı / tebligat",
            "Varsa ifade ve sorgu tutanakları",
            "Kimlik belgesi",
            "Lehe deliller (kamera kaydı, mesaj, belge)",
            "Tanık bilgileri",
            "Sağlık raporları (yaralanma varsa)",
        ],
        "situations": [
            "Hakkımda soruşturma başlatıldı / ifadeye çağrıldım",
            "Suç mağduruyum, şikâyetçi veya katılan olmak istiyorum",
            "Yakınım gözaltında veya tutuklu",
            "Verilen karara itiraz / istinaf / temyiz düşünüyorum",
        ],
        "stages": [
            "Polis / savcılık soruşturma ve ifade aşaması",
            "Asliye / Ağır Ceza Mahkemesi duruşma (kovuşturma) aşaması",
            "Bölge Adliye (istinaf) veya Yargıtay temyiz aşaması",
            "Karar kesinleşti (infaz veya AYM başvurusu)",
        ],
        "urgencies": [
            ("Gözaltı / tutuklama var, acil destek gerekiyor", True),
            ("İfade çağrısı veya tebligat aldım, sürem işliyor", True),
            ("Bu hafta içinde görüşmek istiyorum", False),
            ("Bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. ifade tarihi, ilgili savcılık/mahkeme veya tebligat tarihi",
        "faq": [
            ("İfadeye çağrıldım, avukatsız gitmeli miyim?", "İfade ve sorgu sırasında avukat bulundurmak kanuni bir haktır (CMK 147, 149). İlk ifade dosyanın seyrini belirleyebileceğinden öncesinde hukuki destek almanız önerilir."),
            ("İstinaf veya itiraz süresini kaçırırsam ne olur?", "Süre geçtikten sonra yapılan başvuru reddedilir ve karar kesinleşir. Ceza yargılamasında süreler hak düşürücü niteliktedir."),
            ("HAGB nedir?", "Hükmün açıklanmasının geri bırakılması; belirli şartlarda verilen hükmün denetim süresince sonuç doğurmamasıdır."),
        ],
    },
    {
        "slug": "icra-ve-iflas-hukuku",
        "short": "İcra ve İflas Hukuku",
        "title": "Ankara İcra Avukatı – Ödeme Emrine İtiraz ve Alacak Takibi",
        "h1": "İcra ve İflas Hukuku",
        "desc": "Ödeme emrine itiraz süresi, ilamsız ve kambiyo takibi, haciz işlemleri, itirazın iptali ve menfi tespit davalarında kritik süreler ve ön değerlendirme.",
        "lead": "Alacaklı olarak tahsilat veya borçlu olarak ödeme emri ve haciz karşısında; hak düşürücü süreleri, güncel verileri ve hazırlamanız gereken belgeleri aşağıda bulabilirsiniz.",
        "stats": [
            {"value": "33 milyon+", "label": "2025'te icra dairelerine gelen dosya sayısı", "src": "adalet"},
            {"value": "24 milyon+", "label": "2026'ya devreden derdest icra dosyası", "src": "adalet"},
            {"value": "1.012 gün", "label": "Devreden icra dosyalarının ortalama elden çıkarılma süresi (2025)", "src": "adalet"},
            YARGITAY_HUKUK,
        ],
        "deadlines": [
            ("Ödeme emrine itiraz (ilamsız)", "Tebliğden 7 gün (İİK 62)"),
            ("Kambiyo senedine dayalı takipte itiraz", "Tebliğden 5 gün (İİK 168)"),
            ("İtirazın iptali davası", "İtirazın tebliğinden 1 yıl (İİK 67)"),
            ("İtirazın kaldırılması", "İtirazın tebliğinden 6 ay (İİK 68)"),
            ("İhalenin feshi", "İhaleden / öğrenmeden 7 gün (İİK 134)"),
            ("İstirdat davası", "Ödemeden itibaren 1 yıl (İİK 72)"),
        ],
        "docs": [
            "Ödeme emri veya takip dosya numarası",
            "Sözleşme, fatura, çek / senet",
            "Mahkeme ilamı (varsa)",
            "Ödeme dekontları",
            "Yazışmalar ve ihtarnameler",
            "Maaş bordrosu (haciz itirazı için)",
        ],
        "situations": [
            "Bana ödeme emri tebliğ edildi, itiraz etmek istiyorum",
            "Alacağımı icra takibiyle tahsil etmek istiyorum",
            "Maaşıma, banka hesabıma veya aracıma haciz geldi",
            "Çek, bono (senet) veya fatura alacağı takibi",
        ],
        "stages": [
            "Henüz takip başlatılmadı, belge incelemesi aşaması",
            "Ödeme emri tebliğ edildi veya icra takibi açıldı",
            "Haciz, kıymet takdiri veya satış aşaması",
            "İtirazın iptali / menfi tespit / icra mahkemesi aşaması",
        ],
        "urgencies": [
            ("Ödeme emri tebliğ edildi, itiraz sürem (5–7 gün) işliyor", True),
            ("Haciz veya satış işlemi uygulandı, acil müdahale gerekiyor", True),
            ("Bu hafta içinde görüşmek istiyorum", False),
            ("Bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. tebligat tarihi, icra müdürlüğü / dosya numarası veya alacak tutarı",
        "faq": [
            ("Ödeme emrine itiraz etmezsem ne olur?", "Süre içinde itiraz edilmezse takip kesinleşir ve alacaklı haciz isteyebilir. Süre tebliğ tarihinden itibaren işlemeye başlar."),
            ("Maaşın ne kadarı haczedilebilir?", "Kural olarak maaşın 1/4'ünden az olmamak üzere icra müdürlüğünün belirleyeceği kısmı haczedilebilir; nafaka alacaklarında farklı kurallar uygulanır."),
            ("İtirazın iptali davası açmak için arabuluculuk şart mı?", "Ticari nitelikteki alacaklarda ve belirli uyuşmazlıklarda dava açmadan önce arabulucuya başvurmak dava şartıdır."),
        ],
    },
    {
        "slug": "ortakligin-giderilmesi-izale-i-suyu",
        "short": "İzale-i Şuyu & Gayrimenkul",
        "title": "İzale-i Şuyu (Ortaklığın Giderilmesi) ve Muhdesatın Aidiyeti – Ankara",
        "h1": "Ortaklığın Giderilmesi (İzale-i Şuyu) ve Gayrimenkul",
        "desc": "Hisseli tapularda ortaklığın giderilmesi, zorunlu arabuluculuk, muhdesatın aidiyeti, tapu iptal-tescil ve ecrimisil davaları için bilgilendirme ve ön değerlendirme.",
        "lead": "Hisseli tapularda ortaklığın sona erdirilmesi, taşınmaz üzerindeki yapı ve ağaçların aidiyeti (muhdesat), tapu iptal-tescil ve ecrimisil konularında kritik bilgileri inceleyebilirsiniz.",
        "stats": [
            {"value": "1 Eylül 2023", "label": "Ortaklığın giderilmesinde arabuluculuğun dava şartı olduğu tarih", "src": None},
            BAM_HUKUK,
            YARGITAY_HUKUK,
            BOZMA_HUKUK,
        ],
        "deadlines": [
            ("Ortaklığın giderilmesi talebi", "Süreye bağlı değildir, her zaman istenebilir (TMK 698)"),
            ("Arabuluculuk başvurusu", "Dava açmadan önce zorunlu (1 Eylül 2023'ten itibaren)"),
            ("İstinaf ve temyiz", "Tebliğden 2 hafta (HMK 345, 361)"),
            ("İhalenin feshi", "7 gün (İİK 134)"),
        ],
        "docs": [
            "Tapu kaydı / tapu senedi",
            "Veraset ilamı (miras yoluyla gelen paylarda)",
            "Paydaşların adres bilgileri",
            "Yapı / ağaç için fatura, fotoğraf, tanık (muhdesat)",
            "Varsa kira veya kullanım sözleşmeleri",
            "Emlak vergisi değeri",
        ],
        "situations": [
            "Hisseli tapum var, ortaklığı sona erdirmek istiyorum",
            "Bana ortaklığın giderilmesi davası açıldı",
            "Taşınmaza bina veya ağaç yaptım (muhdesat aidiyeti)",
            "Tapu iptal-tescil veya ecrimisil talebim var",
        ],
        "stages": [
            "Paydaşlarla anlaşma sağlanamadı, henüz başvuru yapılmadı",
            "Zorunlu arabuluculuk görüşmesi aşaması",
            "Sulh / Asliye Hukuk Mahkemesi'nde dava devam ediyor",
            "Satış memurluğu / ihale veya istinaf-temyiz aşaması",
        ],
        "urgencies": [
            ("Dava dilekçesi, arabuluculuk daveti veya satış ilanı tebliğ edildi", True),
            ("Kıymet takdiri veya ihale süreci için sürem işliyor", True),
            ("Bu hafta içinde ön görüşme yapmak istiyorum", False),
            ("Bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. taşınmazın bulunduğu il/ilçe, hissedar sayısı, varsa tebligat tarihi",
        "faq": [
            ("Hisseli tapu tek başına satılabilir mi?", "Paydaş kendi payını satabilir; ancak diğer paydaşların önalım (şufa) hakkı doğabilir. Taşınmazın tamamının satışı için anlaşma veya ortaklığın giderilmesi davası gerekir."),
            ("Zorunlu arabuluculuğa başvurmadan dava açılabilir mi?", "Hayır. 1 Eylül 2023 itibarıyla ortaklığın giderilmesi davalarında arabuluculuğa başvuru dava şartıdır."),
            ("Muhdesat davası açmazsam ne olur?", "Taşınmaz üzerindeki bina veya ağaçların değeri tüm paydaşlar arasında pay oranında paylaştırılır. Yapıyı siz yaptıysanız hak kaybı yaşamamak için muhdesat tespiti önem taşır."),
        ],
    },
    {
        "slug": "miras-hukuku",
        "short": "Miras Hukuku",
        "title": "Ankara Miras Avukatı – Mirasın Reddi, Tenkis ve Muris Muvazaası",
        "h1": "Miras Hukuku",
        "desc": "Mirasçılık belgesi, mirasın reddi süresi, saklı pay ihlali (tenkis), muris muvazaası ve vasiyetname uyuşmazlıkları hakkında kritik süreler ve ön değerlendirme.",
        "lead": "Mirasçılık belgesinden terekenin paylaşımına; mirasın reddi, saklı pay ihlali (tenkis), muris muvazaası ve vasiyetname uyuşmazlıklarında dikkat edilmesi gereken süreleri ve belgeleri inceleyebilirsiniz.",
        "stats": [
            {"value": "3 ay", "label": "Mirası reddetme süresi – kaçırılırsa borçlar da mirasçıya geçebilir", "src": None},
            BAM_HUKUK,
            YARGITAY_HUKUK,
            BOZMA_HUKUK,
        ],
        "deadlines": [
            ("Mirasın reddi", "Ölümü öğrenmeden itibaren 3 ay (TMK 606)"),
            ("Tenkis davası", "Saklı payın zedelendiğini öğrenmeden 1 yıl, her halde 10 yıl (TMK 571)"),
            ("Vasiyetnamenin iptali", "Öğrenmeden 1 yıl, her halde 10 yıl (TMK 559)"),
            ("Muris muvazaası", "Zamanaşımı veya hak düşürücü süreye tabi değildir"),
        ],
        "docs": [
            "Ölüm belgesi",
            "Nüfus kayıt örneği (mirasçılar)",
            "Veraset ilamı",
            "Tapu ve banka kayıtları",
            "Vasiyetname (varsa)",
            "Murisin sağlığında yaptığı devirlere ilişkin belgeler",
        ],
        "situations": [
            "Mirasçılık belgesi almak ve miras paylaşımı yapmak istiyorum",
            "Mirası reddetmek istiyorum (borçlu tereke)",
            "Murisimiz sağlığında malını başkasına devretmiş (muvazaa / tenkis)",
            "Vasiyetnamenin açılmasına veya içeriğine itiraz etmek istiyorum",
        ],
        "stages": [
            "Vefat sonrası henüz resmi işlem başlatılmadı",
            "Veraset ilamı alındı, tereke tespiti veya paylaşım aşaması",
            "Arabuluculuk veya mahkeme davası devam ediyor",
            "Karar verildi (istinaf veya Yargıtay aşaması)",
        ],
        "urgencies": [
            ("Vefatın üzerinden 3 ay geçmedi (mirasın reddi süresi işliyor)", True),
            ("Mirasla ilgili tebligat veya dava dilekçesi aldım", True),
            ("Bu hafta içinde ön görüşme yapmak istiyorum", False),
            ("Bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. vefat tarihi, mirasçı sayısı, varsa taşınmaz veya borç bilgisi",
        "faq": [
            ("Mirası reddetmezsem borçları ödemek zorunda mıyım?", "Süresi içinde reddedilmeyen mirasta mirasçılar terekenin borçlarından da sorumlu olur. Ölüm tarihinde tereke açıkça borca batıksa miras reddedilmiş sayılır; ancak bunun tespiti için dava gerekebilir."),
            ("Muris muvazaası nedir?", "Mirasbırakanın mirasçılardan mal kaçırmak amacıyla gerçekte bağışladığı taşınmazı tapuda satış gibi göstermesidir. Bu devirlere karşı açılan tapu iptal ve tescil davası süreye bağlı değildir."),
            ("Saklı pay nedir?", "Kanunun bazı mirasçılara (altsoy, ana-baba, eş) tanıdığı ve vasiyetle ortadan kaldırılamayan miras payıdır. İhlal edilirse tenkis davası açılır."),
        ],
    },
    {
        "slug": "kurumsal-hukuki-danismanlik",
        "short": "Kurum Danışmanlığı",
        "title": "Şirket Avukatı Ankara – Sözleşme, Ticari Alacak ve Danışmanlık",
        "h1": "Kurum ve Şirket Danışmanlığı",
        "desc": "Şirketler ve kurumlar için sözleşme hazırlama ve inceleme, noter ihtarnameleri, ticari arabuluculuk, alacak takibi ve sürekli hukuki danışmanlık.",
        "lead": "Kurum ve şirketler için sözleşme yönetimi, ihtarname, ticari alacak tahsili, zorunlu ticari arabuluculuk ve hukuki risk analizi konularında düzenli bilgilendirme ve ön değerlendirme.",
        "stats": [
            {"value": "33 milyon+", "label": "2025'te icra dairelerine gelen dosya – tahsilat riskinin boyutu", "src": "adalet"},
            YARGITAY_HUKUK,
            BOZMA_HUKUK,
            {"value": "10 yıl", "label": "Genel zamanaşımı süresi (TBK 146) – birçok alacakta 5 yıl", "src": None},
        ],
        "deadlines": [
            ("Ticari satımda açık ayıp ihbarı", "Teslimden itibaren 2 gün; açık olmayan ayıpta 8 gün içinde inceleme (TTK 23)"),
            ("Genel zamanaşımı", "10 yıl (TBK 146)"),
            ("Kira, faiz, hizmet alacakları vb.", "5 yıl (TBK 147)"),
            ("İtirazın iptali davası", "1 yıl (İİK 67)"),
        ],
        "docs": [
            "Ticaret sicil gazetesi ve imza sirküleri",
            "Sözleşmeler",
            "Fatura ve irsaliyeler",
            "Cari hesap ekstreleri",
            "Yazışmalar ve ihtarnameler",
            "Önceki dava / takip bilgileri",
        ],
        "situations": [
            "Sözleşme hazırlatmak veya mevcut sözleşmeyi inceletmek istiyorum",
            "Tahsil edemediğimiz ticari alacağımız var",
            "Şirketimize dava, ihtarname veya icra takibi yöneltildi",
            "Kurumumuz için sürekli hukuki danışmanlık almak istiyoruz",
        ],
        "stages": [
            "Önleyici hukuki destek / sözleşme hazırlığı aşaması",
            "Noter ihtarnamesi veya zorunlu ticari arabuluculuk aşaması",
            "Ticari dava veya icra takibi devam ediyor",
            "Sürekli aylık kurumsal danışmanlık kapsamı görüşmesi",
        ],
        "urgencies": [
            ("Şirkete tebligat / dava dilekçesi veya ödeme emri ulaştı", True),
            ("Sözleşme veya ihtarname konusunda acil inceleme gerekiyor", True),
            ("Bu hafta içinde toplantı planlamak istiyorum", False),
            ("Kapsam ve süreç hakkında bilgi almak istiyorum", False),
        ],
        "note_hint": "Ör. şirket faaliyet alanı, konu özeti veya varsa tebligat tarihi",
        "faq": [
            ("Ticari davalarda arabuluculuk zorunlu mu?", "Konusu bir miktar paranın ödenmesi olan ticari davalarda dava açmadan önce arabulucuya başvurmak dava şartıdır (TTK 5/A)."),
            ("Sürekli danışmanlık nasıl işler?", "Kurumun ihtiyacına göre belirlenen kapsamda sözleşme incelemesi, hukuki görüş ve dosya takibi yapılır; ücret Avukatlık Asgari Ücret Tarifesi'nin altında olamaz."),
            ("Alacağım zamanaşımına uğrar mı?", "Alacağın türüne göre 2, 5 veya 10 yıllık zamanaşımı süreleri vardır. İcra takibi ve dava açılması zamanaşımını keser."),
        ],
    },
    {
        "slug": "sigorta-hukuku",
        "short": "Sigorta Hukuku",
        "title": "Ankara Sigorta Avukatı – Trafik Kazası, Değer Kaybı ve Tahkim",
        "h1": "Sigorta Hukuku",
        "desc": "Ankara Kızılay'da trafik kazası tazminatları, araç değer kaybı, bedeni zarar, kasko/poliçe uyuşmazlıkları ve Sigorta Tahkim Komisyonu başvuruları hakkında bilgilendirme ve ön değerlendirme.",
        "lead": "Trafik kazalarından doğan araç değer kaybı, bedeni zarar ve destekten yoksun kalma tazminatları ile kasko ve sigorta poliçelerinden kaynaklanan uyuşmazlıklarda kritik süreleri ve belgeleri inceleyebilirsiniz.",
        "stats": [
            {"value": "15 gün", "label": "Tahkim öncesi sigorta şirketine yazılı başvuruda yasal cevap süresi", "src": None},
            {"value": "10 gün", "label": "Sigorta Tahkim Komisyonu kararına karşı itiraz süresi", "src": None},
            YARGITAY_HUKUK,
            BOZMA_HUKUK,
        ],
        "deadlines": [
            ("Sigorta şirketine yazılı başvuru", "Tahkim veya dava öncesi zorunlu; 15 gün (trafikte 15 gün / diğerlerinde 15 iş günü) beklenir"),
            ("Trafik kazası tazminat zamanaşımı", "Öğrenmeden 2 yıl, her halde 10 yıl; suç teşkil eden fiilde uzamış ceza zamanaşımı (KTK 109)"),
            ("Sigorta sözleşmesinden doğan talepler", "2 yıl, her halde rizikodan itibaren 6 yıl (TTK 1420)"),
            ("Sigorta Tahkim Komisyonu kararına itiraz", "Kararın tebliğinden itibaren 10 gün (5684 s. K. m. 30/12)"),
        ],
        "docs": [
            "Kaza tespit tutanağı veya polis/jandarma raporu",
            "Sigorta poliçeleri (trafik / kasko / ferdi kaza)",
            "Ekspertiz raporu ve onarım faturaları",
            "Ruhsat ve ehliyet fotokopisi",
            "Sağlık / maluliyet / epikriz raporları (yaralanma varsa)",
            "Sigorta şirketine yapılan başvuru ve ret/ödeme yazıları",
        ],
        "situations": [
            "Trafik kazası sonrası araç değer kaybı talep ediyorum",
            "Kazada yaralanma veya vefat nedeniyle tazminat talebim var",
            "Sigorta şirketi hasar ödemesini reddetti veya eksik ödedi",
            "Sigorta şirketinin rücu / tazminat talebine karşı destek arıyorum",
        ],
        "stages": [
            "Kaza / hasar yeni gerçekleşti, henüz sigortaya başvurulmadı",
            "Sigorta şirketine yazılı başvuru yapıldı, cevap bekleniyor veya ret geldi",
            "Sigorta Tahkim Komisyonu veya mahkeme aşaması",
            "İtiraz / istinaf / Yargıtay aşaması",
        ],
        "urgencies": [
            ("Sigorta şirketinden ret yazısı veya eksik ödeme geldi", True),
            ("Hakkımda rücu takibi / dava dilekçesi tebliğ edildi", True),
            ("Bu hafta içinde ön görüşme yapmak istiyorum", False),
            ("Haklarım hakkında bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. kaza tarihi, hasar/değer kaybı durumu, sigorta şirketinden yanıt gelip gelmediği",
        "faq": [
            ("Sigorta Tahkim Komisyonu'na başvurmadan önce sigorta şirketine yazmak zorunlu mu?", "Evet. 5684 sayılı Sigortacılık Kanunu uyarınca Komisyona başvurmadan önce ilgili sigorta şirketine yazılı başvuru yapılması ve 15 günlük (iş günü) yasal sürenin beklenmesi gerekir."),
            ("Araç değer kaybı hangi durumlarda istenebilir?", "Trafik kazasında kusuru bulunmayan veya kısmen kusurlu olan araç sahibi, onarım sonrası aracın ikinci el piyasa değerinde oluşan düşüşü karşı tarafın trafik sigortasından talep edebilir."),
            ("Eksik ödeme yapılırsa fark talep edilebilir mi?", "İbraname imzalanmış olsa dahi ödemenin yapıldığı tarihten itibaren 2 yıl içinde gerçek zarar ile ödenen tutar arasındaki açık farkın talep edilmesi mümkündür (KTK 111)."),
        ],
    },
    {
        "slug": "is-hukuku",
        "short": "İş Hukuku",
        "title": "Ankara İş Hukuku Avukatı – Kıdem, İhbar Tazminatı ve İşe İade",
        "h1": "İş Hukuku",
        "desc": "Ankara Kızılay'da kıdem ve ihbar tazminatı, işe iade davaları, fazla mesai alacakları, zorunlu arabuluculuk ve iş kazası tazminatları hakkında kritik süreler ve ön değerlendirme.",
        "lead": "İşçi veya işveren açısından fesih süreçleri, kıdem ve ihbar tazminatı, işe iade, fazla mesai alacakları ve zorunlu arabuluculuk görüşmelerinde hak düşürücü süreleri ve gerekli belgeleri inceleyebilirsiniz.",
        "stats": [
            {"value": "1 ay", "label": "İşe iade için fesih tebliğinden itibaren arabulucuya başvuru süresi", "src": None},
            {"value": "5 yıl", "label": "Kıdem, ihbar, fazla mesai ve yıllık izin alacaklarında zamanaşımı", "src": None},
            YARGITAY_HUKUK,
            BOZMA_HUKUK,
        ],
        "deadlines": [
            ("İşe iade için zorunlu arabuluculuk", "Fesih bildiriminin tebliğinden itibaren 1 ay (İş K. 20)"),
            ("Arabuluculuk sonrası işe iade davası", "Anlaşamama son tutanağından itibaren 2 hafta (İş K. 20)"),
            ("İşçilik alacaklarında zorunlu arabuluculuk", "Dava açmadan önce dava şartıdır (7036 s. K. m. 3)"),
            ("Kıdem, ihbar, fazla mesai, yıllık izin", "5 yıllık zamanaşımı süresi (İş K. Ek m. 3; TBK 147)"),
            ("İstinaf ve temyiz başvurusu", "Gerekçeli kararın tebliğinden itibaren 2 hafta (HMK 345, 361)"),
        ],
        "docs": [
            "İş sözleşmesi ve varsa ek protokoller",
            "Fesih bildirimi veya istifa / ibraname belgeleri",
            "SGK hizmet dökümü ve işten çıkış kodu",
            "Maaş bordroları ve banka maaş dekontları",
            "Puantaj, vardiya çizelgesi, e-posta / mesaj kayıtları",
            "İş kazası varsa tutanak ve sağlık raporları",
        ],
        "situations": [
            "İşten çıkarıldım, kıdem / ihbar tazminatı haklarımı öğrenmek istiyorum",
            "İşe iade davası açmak istiyorum",
            "Fazla mesai, yıllık izin veya ödenmemiş maaş alacağım var",
            "İşveren olarak fesih, arabuluculuk veya iş davası konusunda destek arıyorum",
        ],
        "stages": [
            "Henüz fesih sonrası işlem yapılmadı / istifa veya fesih aşaması",
            "Zorunlu arabuluculuk başvurusu yapıldı veya görüşme aşaması",
            "İş Mahkemesi'nde dava devam ediyor",
            "İstinaf (Bölge Adliye) veya Yargıtay aşaması",
        ],
        "urgencies": [
            ("Fesih bildirimi tebliğ edildi, 1 aylık işe iade sürem işliyor", True),
            ("Arabuluculuk son tutanağı düzenlendi (2 haftalık dava sürem var) veya tebligat aldım", True),
            ("Bu hafta içinde ön görüşme yapmak istiyorum", False),
            ("Haklarım hakkında bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. çalışma süresi, işten çıkış tarihi/nedeni, varsa arabuluculuk tutanak tarihi",
        "faq": [
            ("İşe iade davası açabilmek için hangi şartlar gerekir?", "İşyerinde en az 30 işçi çalışıyor olması, işçinin en az 6 aylık kıdeminin bulunması, belirsiz süreli iş sözleşmesiyle çalışması ve feshin tebliğinden itibaren 1 ay içinde arabulucuya başvurulması gerekir."),
            ("İbraname imzaladıysam tazminat talep edebilir miyim?", "İş sözleşmesinin sona ermesinden itibaren en az 1 ay geçmeden düzenlenen veya gerçek alacak tutarını banka yoluyla eksiksiz karşılamayan ibra sözleşmeleri geçersiz sayılabilir (TBK 420)."),
            ("İşçilik alacaklarında arabuluculuk zorunlu mu?", "Evet. Kıdem, ihbar, fazla mesai, yıllık izin ve işe iade taleplerinde dava açmadan önce arabulucuya başvurmak kanuni zorunluluktur."),
        ],
    },
    {
        "slug": "kira-hukuku",
        "short": "Kira Hukuku",
        "title": "Ankara Kira Avukatı – Tahliye, Kira Tespiti ve Arabuluculuk",
        "h1": "Kira Hukuku",
        "desc": "Ankara Kızılay'da tahliye davaları, tahliye taahhütnamesi, kira tespit ve uyarlama davaları, ödenmeyen kira alacakları ve zorunlu arabuluculuk hakkında kritik süreler ve ön değerlendirme.",
        "lead": "Kiracı ve kiraya veren arasındaki tahliye, kira bedelinin tespiti, tahliye taahhütnamesi, ödenmeyen kira alacakları ve zorunlu arabuluculuk konularında kritik süreleri ve belgeleri inceleyebilirsiniz.",
        "stats": [
            {"value": "1 Eylül 2023", "label": "Kira uyuşmazlıklarında arabuluculuğun dava şartı olduğu tarih", "src": None},
            {"value": "1 ay", "label": "Tahliye taahhüdü veya ihtiyaç nedeniyle dava açma süresi", "src": None},
            YARGITAY_HUKUK,
            BOZMA_HUKUK,
        ],
        "deadlines": [
            ("Zorunlu arabuluculuk", "Kira uyuşmazlıklarında dava açmadan önce zorunludur (1 Eylül 2023'ten itibaren)"),
            ("Tahliye taahhütnamesine dayalı işlem", "Taahhüt edilen tahliye tarihinden itibaren 1 ay içinde icra veya dava (TBK 352/1)"),
            ("İhtiyaç nedeniyle tahliye davası", "Süre bitiminden itibaren 1 ay içinde (önceden yazılı bildirimle süre uzar - TBK 350, 353)"),
            ("Ödenmeyen kira ihtarı (temerrüt)", "Konut ve çatılı işyerlerinde en az 30 gün ödeme süresi tanınır (TBK 315, İİK 269)"),
            ("Kira tespit davası bildirimi", "Yeni dönemden en az 30 gün önce dava veya yazılı bildirim (TBK 345)"),
        ],
        "docs": [
            "Yazılı kira sözleşmesi",
            "Tahliye taahhütnamesi (varsa)",
            "Kira ödeme dekontları ve banka kayıtları",
            "Noter ihtarnameleri ve yazılı bildirimler",
            "Tapu kaydı (yeni malik veya ihtiyaç iddiasında)",
            "Arabuluculuk başvuru veya son tutanak belgeleri",
        ],
        "situations": [
            "Kiracım kirayı ödemiyor veya tahliye etmek istiyorum",
            "İhtiyaç nedeniyle veya tahliye taahhüdüne dayanarak tahliye istiyorum",
            "Kira bedelinin tespiti / güncellenmesi davası açmak istiyorum",
            "Kiraya veren bana tahliye davası, ihtar veya icra takibi gönderdi",
        ],
        "stages": [
            "Henüz resmi işlem başlatılmadı / sözleşme inceleme aşaması",
            "İhtarname gönderildi veya icra takibi başlatıldı",
            "Zorunlu arabuluculuk görüşmesi aşaması",
            "Sulh Hukuk Mahkemesi'nde dava devam ediyor (veya istinaf)",
        ],
        "urgencies": [
            ("İcra ödeme emri (örnek 13), ihtarname veya dava dilekçesi tebliğ edildi", True),
            ("Tahliye taahhüdü / sözleşme yenileme sürem dolmak üzere (30 gün / 1 ay)", True),
            ("Bu hafta içinde ön görüşme yapmak istiyorum", False),
            ("Haklarım hakkında bilgi almak istiyorum, acelem yok", False),
        ],
        "note_hint": "Ör. konut/işyeri ayrımı, kira başlangıç tarihi, tahliye taahhüdü veya ihtar tarihi",
        "faq": [
            ("Kira davalarında arabuluculuk zorunlu mu?", "Evet. 1 Eylül 2023 tarihinden itibaren ilamsız icra yoluyla tahliye hariç kira ilişkisinden doğan uyuşmazlıklarda dava açmadan önce arabulucuya başvurmak zorunludur."),
            ("Kirayı ödemeyen kiracıya karşı ne yapılabilir?", "Örnek 13 ödeme emriyle tahliye talepli icra takibi başlatılabilir; 30 günlük yasal süre içinde ödeme yapılmazsa icra mahkemesinden tahliye talep edilebilir. Ayrıca aynı kira yılı içinde iki haklı ihtar tahliye sebebi oluşturur."),
            ("Kira tespit davası hangi kira süresinden sonra açılabilir?", "Taraflar arasında yenilenen kira dönemlerinde yeni kira bedelinin rayice göre belirlenmesi için her zaman açılabilir; 5 yılı aşan kira sözleşmelerinde hâkim TÜFE sınırıyla bağlı kalmaksızın rayiç bedele göre hakkaniyete uygun tespit yapar (TBK 344/3)."),
        ],
    },
]

e = html.escape


def stat_html(s):
    if s.get("src"):
        name, url = SRC[s["src"]]
        note = f'<a class="stat__src" href="{e(url)}" target="_blank" rel="noopener nofollow">Kaynak: {e(name.split(",")[0])}</a>'
    else:
        note = '<span class="stat__src">Kaynak: mevzuat</span>'
    return f'<div class="stat"><strong>{e(s["value"])}</strong><span>{e(s["label"])}</span>{note}</div>'


def page(a):
    url = f"{SITE}/calisma-alanlari/{a['slug']}.html"
    used = []
    for s in a["stats"]:
        if s.get("src") and s["src"] not in used:
            used.append(s["src"])

    deadlines = "\n".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in a["deadlines"])
    docs = "\n".join(f"<li>{e(d)}</li>" for d in a["docs"])
    sit = "\n".join(f'<label class="opt"><input type="radio" name="durum" value="{e(s)}"><span>{e(s)}</span></label>' for s in a["situations"])
    stage = "\n".join(f'<label class="opt"><input type="radio" name="asama" value="{e(s)}"><span>{e(s)}</span></label>' for s in a["stages"])
    urgency = "\n".join(
        f'<label class="opt"><input type="radio" name="aciliyet" value="{e(label)}"{" data-urgent=\"true\"" if is_urgent else ""}><span>{e(label)}</span></label>'
        for label, is_urgent in a["urgencies"]
    )
    faq = "\n".join(f"<details><summary>{e(q)}</summary><p>{e(ans)}</p></details>" for q, ans in a["faq"])
    others = "\n".join(f'<a href="{o["slug"]}.html">{e(o["short"])} →</a>' for o in AREAS if o is not a)
    footer_areas = "\n".join(f'        <a href="{o["slug"]}.html">{e(o["short"])}</a>' for o in AREAS)
    sources = "\n".join(f'<li><a href="{e(SRC[k][1])}" target="_blank" rel="noopener nofollow">{e(SRC[k][0])}</a></li>' for k in used)

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "name": a["h1"],
                "serviceType": a["short"],
                "url": url,
                "description": a["desc"],
                "areaServed": "Ankara",
                "provider": {"@id": f"{SITE}/#hukuk-burosu"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Ana Sayfa", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Çalışma Alanları", "item": f"{SITE}/#calisma-alanlari"},
                    {"@type": "ListItem", "position": 3, "name": a["short"], "item": url},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}}
                    for q, ans in a["faq"]
                ],
            },
        ],
    }

    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(a["title"])} | Av. Berna Şenol</title>
  <meta name="description" content="{e(a["desc"])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#0f1c30">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="tr_TR">
  <meta property="og:site_name" content="Av. Berna Şenol Hukuk Bürosu">
  <meta property="og:title" content="{e(a["title"])}">
  <meta property="og:description" content="{e(a["desc"])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/img/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="../assets/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../assets/css/style.css">
  <script type="importmap">{{"imports":{{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}}}</script>
  <script type="module" src="../assets/js/scene3d.js"></script>
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body class="area-page">
  <div class="progress" aria-hidden="true"><span></span></div>
  <a class="skip" href="#degerlendirme">Ön değerlendirmeye geç</a>
  <div class="topbar">
    <div class="container topbar__inner">
      <div class="topbar__meta">
        <span><span class="topbar__dot" aria-hidden="true"></span>Ankara · Kızılay</span>
        <span>Pzt – Cum · 09:00 – 18:00</span>
      </div>
      <div class="topbar__links">
        <a href="tel:+{PHONE}">0507 496 13 89</a>
        <a href="https://www.instagram.com/bs.hukukk" target="_blank" rel="noopener">Instagram · @bs.hukukk</a>
      </div>
    </div>
  </div>
  <header class="header" id="top">
    <div class="container header__inner">
      <a href="../index.html" class="logo" aria-label="Av. Berna Şenol ana sayfa">
        <span class="logo__mark">BŞ</span>
        <span class="logo__text">Av. Berna Şenol<small>Hukuk Bürosu</small></span>
      </a>
      <button class="nav-toggle" aria-label="Menüyü aç" aria-expanded="false"><span></span><span></span><span></span></button>
      <nav class="nav" aria-label="Ana menü">
        <a href="#rakamlar">Rakamlar</a>
        <a href="#sureler">Kritik Süreler</a>
        <a href="#sss">S.S.S.</a>
        <a href="../index.html#calisma-alanlari">Tüm Alanlar</a>
        <a href="#degerlendirme" class="btn btn--small">Ön Değerlendirme</a>
      </nav>
    </div>
  </header>

  <main>
    <section class="area-hero">
      <div class="hero__visual area-hero__visual" aria-hidden="true"><canvas data-scene="scales"></canvas></div>
      <div class="container">
        <nav class="crumbs" aria-label="Sayfa yolu"><a href="../index.html">Ana Sayfa</a> / <a href="../index.html#calisma-alanlari">Çalışma Alanları</a> / <span>{e(a["short"])}</span></nav>
        <p class="eyebrow eyebrow--light">Çalışma Alanı</p>
        <h1>{e(a["h1"])}</h1>
        <p class="area-hero__lead">{e(a["lead"])}</p>
        <div class="hero__actions">
          <a href="#degerlendirme" class="btn">{e(a["short"])} Ön Değerlendirmesi</a>
          <a href="#sureler" class="btn btn--ghost-light">Kritik Süreleri Gör</a>
        </div>
      </div>
    </section>

    <section class="section" id="rakamlar">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow">Rakamlarla</p>
          <h2>Türkiye'de bu alanda genel tablo</h2>
        </div>
        <div class="stats">{"".join(stat_html(s) for s in a["stats"])}</div>
        <p class="fine">İstatistikler genel eğilimi gösterir; somut bir dosyanın sonucu veya süresi hakkında taahhüt niteliği taşımaz.</p>
      </div>
    </section>

    <section class="section section--tint" id="sureler">
      <div class="container two-col">
        <div>
          <p class="eyebrow">Dikkat</p>
          <h2>Kaçırılmaması gereken süreler</h2>
          <p class="section__sub">Bu sürelerin çoğu hak düşürücüdür: geçtikten sonra hak kullanılamaz.</p>
          <table class="deadlines"><tbody>
{deadlines}
          </tbody></table>
        </div>
        <div>
          <p class="eyebrow">Hazırlık</p>
          <h2>Görüşmeye gelirken</h2>
          <p class="section__sub">İlk görüşmede belgelerin tamamının hazır olması şart değildir; elinizde bulunanlarla başvurabilirsiniz.</p>
          <ul class="checklist">
{docs}
          </ul>
        </div>
      </div>
    </section>

    <section class="section section--dark" id="degerlendirme">
      <div class="container contact">
        <div class="contact__info">
          <p class="eyebrow eyebrow--light">{e(a["short"])} · Ön Değerlendirme</p>
          <h2>4 adımda durumunuzu iletin</h2>
          <p class="contact__lead">{e(a["h1"])} alanındaki durumunuzla ilgili seçimlerinizi yapın; özetiniz WhatsApp üzerinden doğrudan iletilerek ön görüşmeniz planlansın.</p>
          <span class="contact__sla">İş günlerinde en kısa sürede dönüş yapılır</span>
          <ul class="contact__list">
            <li><span>Telefon &amp; WhatsApp</span><a href="tel:+{PHONE}">0507 496 13 89</a></li>
            <li><span>Instagram</span><a href="https://www.instagram.com/bs.hukukk" target="_blank" rel="noopener">@bs.hukukk</a></li>
            <li><span>Konum</span>Ankara · Kızılay (Yüz yüze &amp; Online)</li>
            <li><span>Çalışma Saatleri</span>Pazartesi – Cuma · 09:00 – 18:00</li>
          </ul>
        </div>
        <form class="form wizard" data-area="{e(a["short"])}" novalidate>
          <div class="wizard__bar"><span style="width:25%"></span></div>
          <fieldset class="wizard__step" data-step="1">
            <legend>1 / 4 · {e(a["short"])}: Durumunuz hangisine yakın?</legend>
            {sit}
          </fieldset>
          <fieldset class="wizard__step" data-step="2" hidden>
            <legend>2 / 4 · Konunuz şu an hangi aşamada?</legend>
            {stage}
          </fieldset>
          <fieldset class="wizard__step" data-step="3" hidden>
            <legend>3 / 4 · Ne kadar acil?</legend>
            {urgency}
            <p class="wizard__warn" hidden>Süre işleyen durumlarda gecikme hak kaybına yol açabilir. Lütfen tebligat tarihini mesajınıza ekleyin.</p>
          </fieldset>
          <fieldset class="wizard__step" data-step="4" hidden>
            <legend>4 / 4 · İletişim bilgileriniz</legend>
            <div class="form__row">
              <label>Ad Soyad<input type="text" name="ad" autocomplete="name" placeholder="Adınız Soyadınız"></label>
              <label>Telefon<input type="tel" name="telefon" autocomplete="tel" placeholder="05xx xxx xx xx"></label>
            </div>
            <label>Kısa not (isteğe bağlı)<textarea name="mesaj" rows="3" placeholder="{e(a["note_hint"])}"></textarea></label>
            <label class="check"><input type="checkbox" name="kvkk"> <span><a href="../kvkk.html">KVKK Aydınlatma Metni</a>'ni okudum, kabul ediyorum.</span></label>
          </fieldset>
          <div class="wizard__nav">
            <button type="button" class="btn btn--ghost wizard__back" hidden>Geri</button>
            <button type="button" class="btn wizard__next">Devam</button>
            <button type="submit" class="btn wizard__send" hidden>WhatsApp ile Gönder</button>
          </div>
          <p class="form__msg" role="status" aria-live="polite"></p>
          <p class="form__alt">Form doldurmak istemiyor musunuz? <a href="tel:+{PHONE}">0507 496 13 89</a> numarasını arayın.</p>
        </form>
      </div>
    </section>

    <section class="section" id="sss">
      <div class="container narrow">
        <div class="section__head">
          <p class="eyebrow">Sıkça Sorulanlar</p>
          <h2>{e(a["short"])} hakkında</h2>
        </div>
        <div class="faq">
{faq}
        </div>
        <div class="sources">
          <h3>Kaynaklar</h3>
          <ul>
{sources}
            <li>Mevzuat: TMK, TBK, HMK, CMK, TCK, İİK, TTK – <a href="https://www.mevzuat.gov.tr" target="_blank" rel="noopener nofollow">mevzuat.gov.tr</a></li>
          </ul>
        </div>
        <div class="others">
          <h3>Diğer çalışma alanları</h3>
          <div class="others__links">
{others}
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="container footer__inner">
      <div>
        <strong>Av. Berna Şenol Hukuk Bürosu</strong>
        <p>Ankara · Kızılay</p>
        <p class="footer__links"><a href="../kvkk.html">KVKK Aydınlatma Metni</a></p>
      </div>
      <nav class="footer__areas" aria-label="Çalışma alanları">
{footer_areas}
      </nav>
      <p class="footer__legal">Bu sayfadaki bilgiler genel bilgilendirme amaçlıdır; hukuki görüş veya reklam niteliği taşımaz. Mevzuat ve süreler değişebilir; somut uyuşmazlıklar için bir avukattan görüş alınız. Son güncelleme: {date.today().strftime("%d.%m.%Y")}</p>
      <p class="footer__copy">© <span id="year">{date.today().year}</span> Av. Berna Şenol</p>
    </div>
  </footer>

  <a class="float-wa" href="https://wa.me/{PHONE}" target="_blank" rel="noopener" aria-label="WhatsApp ile iletişime geçin">
    <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.6a10.6 10.6 0 0 1-5.4-1.5l-.4-.2-3.9 1 1-3.8-.2-.4A10.6 10.6 0 1 1 16 26.6zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.3 3.4 14.7 14.7 0 0 0 5.7 5c2.1.9 2.9 1 4 .8a3.4 3.4 0 0 0 2.2-1.6 2.8 2.8 0 0 0 .2-1.6c-.1-.1-.3-.2-.6-.3z"/></svg>
  </a>
  <a class="float-call" href="#degerlendirme">Ön Değerlendirme</a>
  <script src="../assets/js/main.js" defer></script>
</body>
</html>
'''


def sitemap():
    today = date.today().isoformat()
    urls = [f"{SITE}/"] + [f"{SITE}/calisma-alanlari/{a['slug']}.html" for a in AREAS]
    body = "\n".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for a in AREAS:
        with open(os.path.join(OUT, a["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(page(a))
        print("✓", a["slug"])
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap())
    print("✓ sitemap.xml")
