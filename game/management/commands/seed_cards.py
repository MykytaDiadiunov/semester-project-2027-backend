from django.core.management.base import BaseCommand

from game.models import Card, CardRarityChoices

COMMON = CardRarityChoices.COMMON
EPIC = CardRarityChoices.EPIC
LEGENDARY = CardRarityChoices.LEGENDARY

# (name, rarity, description, slogan)
CARDS: list[tuple[str, str, str, str]] = [
    (
        "Piwo zamiast wody w szkolnych automatach",
        COMMON,
        "W każdej szkole i na każdej uczelni stoi automat z darmowym piwem, bo woda jest „zbyt nudna”.",
        "Pij mądrze, głosuj na mnie!",
    ),
    (
        "Gołębie i koty do Sejmu",
        EPIC,
        "Zwierzęta dostają prawo głosu: koty dostają paszporty, a gołębie zostają oficjalną pocztą kraju.",
        "Miau dla wszystkich!",
    ),
    (
        "Czterogodzinny dzień pracy i obowiązkowa drzemka",
        COMMON,
        "Praca od 10 do 14, potem drzemka, obiad i znowu drzemka. Poniedziałek staje się dniem wolnym.",
        "Śpij dłużej, żyj lepiej!",
    ),
    (
        "Pierogi jako waluta narodowa",
        EPIC,
        "Zamiast złotego wprowadzamy pierogi: jeden z mięsem jest wart trzy ruskie. "
        "Inflacja jest niemożliwa, bo pieniądze się zjada.",
        "Pieniądze, które możesz zjeść!",
    ),
    (
        "Gry wideo zamiast matematyki",
        COMMON,
        "Zamiast egzaminu z matematyki gra się mecz rankingowy, a nauczycieli zastępują streamerzy.",
        "Level up, Polsko!",
    ),
    (
        "Podatek od niesparowanych skarpetek",
        COMMON,
        "Za różne skarpetki grozi mandat, a „policja skarpetkowa” kontroluje przechodniów na ulicach.",
        "Para to podstawa!",
    ),
    (
        "Darmowy hot-dog na każdej stacji",
        COMMON,
        "Każdy obywatel dostaje jednego darmowego hot-doga dziennie na dowolnej stacji benzynowej.",
        "Hot-dog to prawo człowieka!",
    ),
    (
        "Hulajnogi dla ministrów",
        COMMON,
        "Rządowe limuzyny idą na sprzedaż, a ministrowie jeżdżą na hulajnogach elektrycznych.",
        "Szybciej niż korki!",
    ),
    (
        "Zakaz budzików przed 10:00",
        COMMON,
        "Dzwonienie, wiercenie i budzenie kogokolwiek przed 10 rano jest zakazane ustawą.",
        "Nikt nie budzi Polaka!",
    ),
    (
        "Disco polo jako hymn narodowy",
        EPIC,
        "Na wszystkich oficjalnych uroczystościach gra disco polo, a prezydent ma obowiązek tańczyć.",
        "Tańczymy dla Polski!",
    ),
    (
        "Darmowe Wi-Fi w każdym lesie",
        COMMON,
        "Router na każdym drzewie, żeby zbierać grzyby i jednocześnie scrollować TikToka.",
        "Grzyby i internet!",
    ),
    (
        "Ministerstwo Memów",
        EPIC,
        "Powstaje osobne ministerstwo, które codziennie publikuje oficjalnego państwowego mema.",
        "Śmiech to zdrowie, mem to prawo!",
    ),
    (
        "Podatek od ananasa na pizzy",
        COMMON,
        "Pizza z ananasem jest objęta podatkiem 200%, a hawajska jest dostępna tylko na receptę.",
        "Pizza bez ananasa to polska klasa!",
    ),
    (
        "Grill w każdy piątek jako święto narodowe",
        COMMON,
        "Każdy piątek jest wolny od pracy na grilla, a państwo rozdaje darmowe kiełbaski.",
        "Grilluj z dumą!",
    ),
    (
        "Sztuczna inteligencja pisze za ciebie egzaminy",
        COMMON,
        "Każdy student ma na egzaminie oficjalnego asystenta AI. Nie trzeba ściągać, skoro to legalne.",
        "Niech myśli maszyna!",
    ),
    (
        "Oceny losowane kostką",
        COMMON,
        "Sesja zostaje odwołana, a ocenę wyznacza rzut kostką. Uczciwie i bez stresu.",
        "Szóstka dla szczęściarzy!",
    ),
    (
        "Lama dla każdego obywatela",
        EPIC,
        "Każda rodzina dostaje od państwa lamę: kosi trawnik, daje wełnę i leczy ze stresu.",
        "Lama w każdym domu!",
    ),
    (
        "Podgrzewanie Bałtyku",
        LEGENDARY,
        "Gigantyczne grzałki na dnie Bałtyku, żeby woda zawsze miała +28°C.",
        "Bałtyk jak Bali!",
    ),
    (
        "Budowa gór na Mazowszu",
        EPIC,
        "Warszawa też zasługuje na góry, więc państwo usypie własne Tatry tuż pod stolicą.",
        "Każdy zasługuje na góry!",
    ),
    (
        "Piżama jako strój oficjalny",
        COMMON,
        "W piżamie można chodzić wszędzie: do biura, na wesele i do parlamentu.",
        "Wygodnie znaczy dumnie!",
    ),
    (
        "Kebab zamiast premii",
        COMMON,
        "Wszystkie roczne premie są wypłacane w kebabach, ostry czy łagodny – do wyboru.",
        "Kebab dla każdego!",
    ),
    (
        "Zakaz prac domowych",
        COMMON,
        "Prace domowe są zakazane ustawą. Nauczyciel, który zada zadanie domowe, dostaje mandat.",
        "Dom jest do odpoczynku!",
    ),
    (
        "Metro w każdej wsi",
        EPIC,
        "Nawet wieś licząca 50 mieszkańców dostanie własną stację metra.",
        "Ze wsi do centrum w 5 minut!",
    ),
    (
        "Debaty jako bitwa rapowa",
        EPIC,
        "Wszystkie debaty polityczne odbywają się jako bitwa rapowa, a zwycięzcę wybiera publiczność.",
        "Polityka z flow!",
    ),
    (
        "Podatek od narzekania",
        COMMON,
        "Każda skarga na pogodę, ceny albo szefa kosztuje 1 złoty.",
        "Mniej marudzenia, więcej działania!",
    ),
    (
        "Darmowa taksówka po imprezie",
        COMMON,
        "Po 2:00 w nocy taksówki są darmowe dla wszystkich, żeby każdy bezpiecznie wrócił do domu.",
        "Wracaj bezpiecznie, wracaj za darmo!",
    ),
    (
        "Podatki losowane na loterii",
        EPIC,
        "Co roku odbywa się losowanie i podatki płaci ten, kto miał pecha. Reszta jest wolna.",
        "Może w tym roku zapłaci sąsiad!",
    ),
    (
        "Smok w każdym mieście",
        EPIC,
        "Kraków ma Smoka Wawelskiego, więc każde miasto dostanie własnego oficjalnego smoka.",
        "Smok — duma narodu!",
    ),
    (
        "Stołówka 24/7 na uczelniach",
        COMMON,
        "Stołówka uczelniana działa całą dobę, a w czasie sesji kawa jest darmowa.",
        "Nauka na pełnym brzuchu!",
    ),
    (
        "Gwarantowany śnieg na Święta",
        COMMON,
        "Jeśli 24 grudnia nie ma śniegu, państwo zwraca pieniądze albo przywozi śnieg ciężarówkami.",
        "Białe Święta albo zwrot pieniędzy!",
    ),
    (
        "Taniec obowiązkowy w kolejkach",
        COMMON,
        "W każdej kolejce dłuższej niż 5 osób włącza się muzyka i wszyscy muszą tańczyć.",
        "Kolejka? Imprezka!",
    ),
    (
        "Przeniesienie Polski nad Morze Śródziemne",
        LEGENDARY,
        "Dość szarej pogody: kraj przeprowadza się na południe razem ze wszystkimi miastami.",
        "Słońce dla wszystkich!",
    ),
    (
        "Babcie na czele armii",
        EPIC,
        "Generałami zostają babcie. Wróg poddaje się po trzecim talerzu zupy.",
        "Nikt nie wygra z babcią!",
    ),
    (
        "Fontanna czekolady w każdym urzędzie",
        COMMON,
        "W każdym urzędzie stanu cywilnego, skarbowym i gminnym stoi fontanna czekolady, "
        "żeby biurokracja była słodka.",
        "Słodka biurokracja!",
    ),
    (
        "TikTok zamiast telewizji publicznej",
        COMMON,
        "Wszystkie wiadomości trwają maksymalnie 15 sekund i lecą do modnej muzyki.",
        "15 sekund prawdy!",
    ),
    (
        "Ministerstwo ds. UFO",
        LEGENDARY,
        "Państwo oficjalnie przygotowuje się do kontaktu z kosmitami, a w każdym mieście powstaje lądowisko.",
        "Prawda jest gdzieś tam!",
    ),
    (
        "Robot-lokaj dla każdego",
        COMMON,
        "Każda rodzina dostaje robota, który zmywa naczynia, prasuje i wynosi śmieci.",
        "Niech robot zmywa!",
    ),
    (
        "Kawa z kranu",
        EPIC,
        "W każdym domu powstaje drugi wodociąg, z którego płynie gorąca kawa.",
        "Kawa płynie dla wszystkich!",
    ),
    (
        "Mandat za wolne chodzenie",
        COMMON,
        "Na chodnikach pojawiają się dwa pasy: szybki i wolny. Kto idzie wolno szybkim pasem, dostaje mandat.",
        "Szybciej, Polsko!",
    ),
    (
        "Kanapowe Igrzyska Olimpijskie",
        COMMON,
        "Nowa narodowa dyscyplina: wygrywa ten, kto najdłużej przeleży na kanapie.",
        "Każdy może być mistrzem!",
    ),
    (
        "Wakacje przez pół roku",
        COMMON,
        "Pół roku nauki i pół roku wakacji, także dla dorosłych.",
        "Pół roku nauki, pół roku plaży!",
    ),
    (
        "Obowiązkowe wąsy dla polityków",
        EPIC,
        "Bez wąsów nie można sprawować funkcji publicznej. Polityczki dostają wąsy do naklejenia.",
        "Wąs to zaufanie!",
    ),
    (
        "Karnet na siłownię dla każdego",
        COMMON,
        "Darmowy karnet dla wszystkich, ale kto nie przyjdzie przez tydzień, płaci karę.",
        "Silna Polska, silne bicepsy!",
    ),
    (
        "Sąd na papier-kamień-nożyce",
        EPIC,
        "Wszystkie spory w sądzie rozstrzyga jedna partia w papier-kamień-nożyce. Szybko i uczciwie.",
        "Sprawiedliwość w trzech ruchach!",
    ),
    (
        "Cofnięcie zegarów o 3 godziny",
        EPIC,
        "Wszyscy śpią o 3 godziny dłużej, a 7 rano oficjalnie staje się 4 rano.",
        "Więcej snu dla każdego!",
    ),
    (
        "Polski program kosmiczny „Ziemniak 1”",
        LEGENDARY,
        "Rakieta napędzana energią z ziemniaków, a pierwszy Polak ma polecieć na Księżyc do 2030 roku.",
        "Polak na Księżycu do 2030!",
    ),
    (
        "Rosół w każdą niedzielę za darmo",
        COMMON,
        "W każdą niedzielę o 13:00 państwo rozdaje wszystkim obywatelom babciny rosół.",
        "Rosół łączy pokolenia!",
    ),
    (
        "Poczta w 5 minut albo paczka gratis",
        COMMON,
        "Jeśli czekasz na poczcie dłużej niż 5 minut, paczkę dostajesz za darmo.",
        "Koniec kolejek na poczcie!",
    ),
    (
        "Zakaz wiercenia w weekendy",
        COMMON,
        "Sąsiadowi z wiertarką w sobotę rano grozi mandat i tydzień bez internetu.",
        "Cisza w niedzielę to świętość!",
    ),
    (
        "Prezydent na jeden dzień dla każdego",
        LEGENDARY,
        "Prezydentura przechodzi po kolei i każdy Polak przez jeden dzień rządzi krajem.",
        "Każdy będzie prezydentem!",
    ),
]


class Command(BaseCommand):
    help = "Create default cards if they do not exist. Existing cards are left untouched."

    def handle(self, *args, **options) -> None:
        created_count = 0
        for name, rarity, description, slogan in CARDS:
            _, created = Card.objects.get_or_create(
                name=name,
                defaults={
                    "rarity": rarity,
                    "description": f"{description}\n\nHasło: „{slogan}”",
                },
            )
            created_count += created

        self.stdout.write(f"Cards: {created_count} created, {len(CARDS) - created_count} already existed")
