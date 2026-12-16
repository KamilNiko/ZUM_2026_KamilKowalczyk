# Dziennik eksperymentów

Jeden wpis na każdy raportowany eksperyment. W Zadaniach 2 do 4 wpisy dotyczą wyłącznie zbioru validation.

## Wpis: Trivial baseline (DummyClassifier, most_frequent)

* Data: 2026-11-29
* Zadanie: 2
* Poziom (A, B albo C): punkt odniesienia poniżej poziomu A (trivial baseline)
* Cel albo hipoteza: dolna granica wyniku. Każdy sensowny model musi ją wyraźnie przekroczyć.
* Reprezentacja i preprocessing: brak (model ignoruje tekst).
* Model i hiperparametry: `DummyClassifier(strategy="most_frequent")`. Zawsze przewiduje najczęstszą klasę w train, czyli `minus`.
* Co jest zamrożone, a co trenowane: „trenowany” jest tylko rozkład klas w train.
* Sposób wyboru hiperparametrów: brak hiperparametrów.
* Seed: 2026 (model jest deterministyczny).
* Wynik na validation (metryka główna i pomocnicze): Macro-F1 = **0,1349** (95% CI z bootstrapu: 0,1259–0,1437); accuracy = 0,3694. F1 dla klas: `minus` 0,5395, pozostałe klasy 0.
* Koszt (czas, sprzęt, pamięć): trenowanie 0,006 s; Apple Silicon (arm64), macOS (Darwin 25.6.0), CPU.
* Pliki z wynikami w `results/`: `validation/dummy_most_frequent_metrics.json`, `validation/dummy_most_frequent_predictions.csv`
* Commit: commit z tagiem `task-2`
* Wnioski: accuracy 0,37 wynika wyłącznie z udziału klasy `minus` w validation (36,9%). Macro-F1 jest bliskie 0,25 × F1(`minus`), co pokazuje, dlaczego accuracy nie nadaje się na metrykę główną przy niezrównoważonych klasach.

## Wpis: TF-IDF + LogisticRegression (baseline poziomu A)

* Data: 2026-11-29
* Zadanie: 2
* Poziom (A, B albo C): A
* Cel albo hipoteza: klasyczny model leksykalny powinien dobrze rozpoznawać recenzje jednoznaczne (`zero`, `minus`, `plus`). Powinien natomiast wyraźnie słabiej radzić sobie z klasą `amb`, bo ambiwalencja zależy od proporcji i kolejności opinii w tekście, a nie od obecności konkretnych słów. Ten wynik jest punktem odniesienia dla HerBERTa w Zadaniu 3.
* Reprezentacja i preprocessing: `TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=50000, sublinear_tf=True)`. Domyślna tokenizacja słów i zamiana na małe litery, bez stemmingu ani lematyzacji. Uzasadnienie wyboru:
    * unigramy i bigramy uchwytują słowa nacechowane oraz proste negacje („nie polecam”, „nie najgorsza”);
    * `min_df=2` usuwa słowa występujące tylko raz (literówki, rzadkie nazwy własne), co zmniejsza ryzyko zapamiętania nazw konkretnych obiektów;
    * `sublinear_tf` łagodzi wpływ długich recenzji z powtarzającymi się słowami.

  Wektoryzator jest pierwszym krokiem `Pipeline`, więc słownik i wagi IDF są dopasowywane (`fit`) wyłącznie na train. Na validation wykonywane jest tylko `transform`.
* Model i hiperparametry: `LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced", random_state=2026)`. Model liniowy jest szybki, stabilny przy wielu rzadkich cechach i interpretowalny (wagi n-gramów). `class_weight="balanced"` kompensuje mniejszą liczność klas `amb` (19,9% train) i `zero` (14,8% train), co jest ważne przy Macro-F1.
* Co jest zamrożone, a co trenowane: całość (słownik TF-IDF, wagi IDF, współczynniki regresji) jest uczona od zera na train.
* Sposób wyboru hiperparametrów: brak strojenia. Wartości pochodzą z materiałów zajęciowych (NB1) i zostały ustalone przed uruchomieniem. Validation służy wyłącznie do jednorazowej ewaluacji.
* Seed: 2026
* Wynik na validation (metryka główna i pomocnicze): Macro-F1 = **0,8093** (95% CI z bootstrapu, 1000 powtórzeń: 0,7845–0,8360); accuracy = 0,8141.

  | Klasa | Precision | Recall | F1 | Liczność |
  |---|---:|---:|---:|---:|
  | `zero` | 0,9333 | 0,9844 | 0,9582 | 128 |
  | `minus` | 0,8544 | 0,8684 | 0,8613 | 304 |
  | `plus` | 0,8638 | 0,7797 | 0,8196 | 236 |
  | `amb` | 0,5783 | 0,6194 | **0,5981** | 155 |

  Macierz pomyłek (wiersze: prawdziwa klasa, kolumny: predykcja):

  | | `zero` | `minus` | `plus` | `amb` |
  |---|---:|---:|---:|---:|
  | **`zero`** | 126 | 2 | 0 | 0 |
  | **`minus`** | 3 | 264 | 3 | 34 |
  | **`plus`** | 5 | 11 | 184 | 36 |
  | **`amb`** | 1 | 32 | 26 | 96 |
* Koszt (czas, sprzęt, pamięć): trenowanie 1,6 s (TF-IDF + LogReg, 6 573 recenzji); Apple Silicon (arm64), macOS (Darwin 25.6.0), CPU, bez GPU. Słownik ma 50 000 cech.
* Pliki z wynikami w `results/`: `validation/tfidf_logreg_metrics.json`, `validation/tfidf_logreg_predictions.csv`
* Commit: commit z tagiem `task-2`
* Wnioski:
    * Model jest o 0,67 Macro-F1 lepszy od trivial baseline. Przedziały ufności się nie nakładają.
    * Klasa `zero` jest niemal bezbłędna (F1 0,96). Teksty neutralne różnią się słownictwem i stylem od opinii.
    * Większość błędów dotyczy klasy `amb`: 129 ze 153 błędów (84%) to pomyłki, w których `amb` jest klasą prawdziwą albo przewidywaną. Między `minus` a `plus` jest tylko 14 pomyłek. Model dobrze rozróżnia polaryzację, ale nie umie ocenić, czy recenzja jest „mieszana”.
    * Pomyłki z `amb` są symetryczne: 70 recenzji jednoznacznych oznaczono jako `amb`, a 59 recenzji `amb` przypisano innym klasom (58 do `minus` albo `plus`, 1 do `zero`). Dla modelu „worek słów” recenzja ambiwalentna to po prostu tekst zawierający słowa z obu biegunów.
    * Wynik potwierdza, że klasa `amb` jest dobrym miejscem do sprawdzenia przewagi HerBERTa w Zadaniu 3. Szerokość CI (ok. ±2,5 p.p.) oznacza, że różnice Macro-F1 mniejsze niż kilka punktów nie będą rozstrzygające.

### Przegląd błędów (TF-IDF + LogReg, validation)

Przykłady wybrane automatycznie przez `src/baseline.py`: pierwsze 3 błędy z udziałem klasy `amb` oraz pierwszy błąd z innej pary klas. Identyfikatory to numery wierszy w oficjalnym zbiorze validation. Pełnych tekstów nie publikuję (zasada prywatności z Zadania 1).

| id | Prawda | Predykcja | Treść (skrót) | Hipoteza |
|---|---|---|---|---|
| 3 | `plus` | `amb` | Hotel, obsługa i jedzenie „rewelacja”, potem dwie drobne wady (stare meble, hotel na wzgórzu), na końcu „z całym sercem polecam”. | Krótka lista wad wnosi negatywne n-gramy („doczepić”, „męczące”, „stare”), a model nie wie, że wady są drobne, a końcowa rekomendacja przesądza o ocenie. Waga zdań i ich pozycja (podsumowanie na końcu) giną w reprezentacji „worek słów”. |
| 7 | `minus` | `amb` | Kilka neutralnych lub pozytywnych faktów („lokalizacja nie najgorsza”, „niby czyste”, „ogrzewanie dobrze działa”) i dużo wad; wniosek: „polecam poszukać czegoś innego”. | Zwroty koncesywne („nie najgorsza”, „**niby** czyste, ale…”) i ironiczne „polecam poszukać czegoś innego” mają pozytywne składowe leksykalne („czyste”, „dobrze”, „polecam”). Model „worek słów” nie rozumie, że „niby” i „ale” osłabiają pochwałę, więc cechy pozytywne równoważą silne cechy negatywne („pachniały nieładnie”, „mocno nieprzyjemny”), a predykcja przesuwa się w stronę `amb`, choć wydźwięk całości jest negatywny. |
| 9 | `minus` | `amb` | Recenzja w formie dwóch list: „Minusy (a było ich wiele)” i „Plusy (a było ich niewiele)”. | Sama struktura „minusy + plusy” jest typowa dla recenzji ambiwalentnych: model widzi zarówno listę wad („nieprane”, „duszno”, „klaustrofobiczny”), jak i listę zalet („bardzo blisko centrum”). Nie uwzględnia jednak proporcji (wiele wad, mało zalet) ani komentarzy w nawiasach („a było ich wiele / niewiele”), które o niej przesądzają. Słowa „minusy” i „plusy” same w sobie mogą też być cechami skorelowanymi z `amb`. Dodatkowo brak spacji w „zasadyPlusy” tworzy nieznany token. |
| 24 | `plus` | `minus` | Wizyta „miła”, lekarka chwalona, ale autorka narzeka, że „nie stać jej” na klinikę (renta), i zaznacza, że „to nie wina Pani Doktor”. | Wydźwięk dotyczy dwóch różnych obiektów: lekarki (pozytywnie) i cen (negatywnie). Etykieta odnosi się do oceny usługi, a model liczy negatywne słowa („nie stać”, „szkoda”, „nic”, „nie ma winy”) i nie odróżnia oceny lekarki od sytuacji życiowej autorki. Negacja odwracająca sens („nie ma winy”) jest dla bigramów trudna. Ten przykład może też być niejednoznaczny dla anotatorów (blisko `amb`). |

Wspólny wzorzec: błędy wynikają z braku informacji o kolejności, proporcji i zakresie opinii. TF-IDF widzi tylko, *jakie* słowa występują, a nie *do czego* się odnoszą i *jak mocno* przeważają. Taki kontekst może uchwycić enkoder kontekstowy (HerBERT, Zadanie 3).

## Wpis: Zamrożony HerBERT-base, mean pooling + LogisticRegression (poziom B, wariant główny)

* Data: 2026-12-16
* Zadanie: 3
* Poziom (A, B albo C): B
* Cel albo hipoteza: kontekstowa reprezentacja z modelu pretrenowanego na polskich korpusach (HerBERT) powinna lepiej uchwycić kolejność, zakres i proporcje opinii niż „worek słów”. Spodziewałem się więc wyższego Macro-F1 niż w TF-IDF, a przede wszystkim wyższego F1 dla `amb` (pytanie eksperymentalne z Zadania 1).
* Reprezentacja i preprocessing: `allegro/herbert-base-cased` @ `50e33e0567be0c0b313832314c586e3df0dc2297`. Tokenizer HerBERT (BPE 50k, *cased*), bez dodatkowego preprocessingu, z tokenami `<s>` i `</s>`. Przycinanie do 512 tokenów od końca (0,94% train, 0,73% validation). Wyjście ostatniej warstwy (`last_hidden_state`), **mean pooling** po tokenach poza paddingiem: wektor 768-wymiarowy. Wariant poolingu ustalony przed uruchomieniem. Opis modelu i lista informacji, których źródła nie podają: README, sekcja „Podejście pretrained”.
* Model i hiperparametry: `Pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000, random_state=2026))`. Hiperparametry LogReg jak w baseline TF-IDF. `max_iter` zwiększone z ostrożności. Później sprawdzone (`src/pretrained_examples.py`): regresja zbiega po 346 iteracjach, a `max_iter=1000` daje identyczne predykcje.
* Co jest zamrożone, a co trenowane: zamrożony cały enkoder (124 442 880 parametrów; `eval()`, `no_grad`, `requires_grad=False`) i tokenizer. Na train uczone są tylko `StandardScaler` (2 × 768 statystyk) i LogReg (3 076 parametrów).
* Sposób wyboru hiperparametrów: brak strojenia. Validation służy do jednorazowej oceny.
* Seed: 2026 (`torch`, `numpy`, LogReg). Ekstrakcja jest deterministyczna: dwa niezależne przebiegi na MPS dały identyczne embeddingi i predykcje.
* Wynik na validation (metryka główna i pomocnicze): Macro-F1 = **0,8215** (95% CI z bootstrapu: 0,7979–0,8463); accuracy = 0,8202. Różnica vs TF-IDF: **+0,0122**, 95% CI z bootstrapu sparowanego: −0,0172…+0,0419 (w 21% losowań różnica ≤ 0).

  | Klasa | Precision | Recall | F1 | Liczność |
  |---|---:|---:|---:|---:|
  | `zero` | 0,9845 | 0,9922 | 0,9883 | 128 |
  | `minus` | 0,8940 | 0,8322 | 0,8620 | 304 |
  | `plus` | 0,8578 | 0,8178 | 0,8373 | 236 |
  | `amb` | 0,5484 | 0,6581 | **0,5982** | 155 |

  Macierz pomyłek (wiersze: prawdziwa klasa, kolumny: predykcja):

  | | `zero` | `minus` | `plus` | `amb` |
  |---|---:|---:|---:|---:|
  | **`zero`** | 127 | 1 | 0 | 0 |
  | **`minus`** | 0 | 253 | 6 | 45 |
  | **`plus`** | 1 | 3 | 193 | 39 |
  | **`amb`** | 1 | 26 | 26 | 102 |
* Koszt (czas, sprzęt, pamięć): Apple M4 Pro (24 GB pamięci współdzielonej), macOS (Darwin 25.6.0). Ekstrakcja na GPU (PyTorch MPS, batch 16): 47,5 s dla train i 6,1 s dla validation. Wczytanie modelu z dysku: 2,5 s. LogReg na CPU: 0,5 s. Szczytowe RSS procesu: 1 015 MB, pamięć sterownika MPS: 2 057 MB. Wagi modelu: ok. 654 MB do pobrania. Dla porównania TF-IDF + LogReg: 1,6 s na CPU.
* Pliki z wynikami w `results/`: `validation/herbert_mean_logreg_metrics.json`, `validation/herbert_mean_logreg_predictions.csv`
* Commit: commit z tagiem `task-3`
* Wnioski:
    * Różnica względem TF-IDF mieści się w granicach niepewności. Nie twierdzę, że zamrożony HerBERT jest lepszy.
    * **Hipoteza o klasie `amb` się nie potwierdziła:** F1 dla `amb` jest takie samo jak w TF-IDF (0,598). HerBERT częściej przewiduje `amb`, więc ma wyższy recall i niższą precision. Zysk pochodzi z `zero` (+0,030 F1) i `plus` (+0,018 F1).
    * Mniej pomyłek `minus`↔`plus` (9 zamiast 14), ale 137 ze 148 błędów (93%) nadal dotyczy `amb`.
    * Modele różnią się na 153 recenzjach: 79 poprawia HerBERT, 74 TF-IDF. Przykłady z Zadania 2 (id 3, 7, 9, 24) pozostają błędne.
    * Koszt budowy cech jest około 34 razy wyższy niż w TF-IDF, a do tego dochodzi pobranie modelu. Na samym CPU ekstrakcja validation trwa 13,0 s (2 razy dłużej niż MPS). Embeddingi CPU i MPS dają identyczne predykcje.
    * Analiza eksploracyjna wg długości: przewaga HerBERTa występuje tylko dla tekstów ≤ 128 tokenów (+0,076 Macro-F1, 95% CI +0,015…+0,143). Dla dłuższych różnica jest bliska zera. Grupy długości wybrałem po zobaczeniu wyników, więc to nie jest dowód.
    * HerBERT jest bardzo pewny także przy błędach (średnio 0,82–0,87 prawdopodobieństwa przewidzianej klasy), więc jego pewność słabo ostrzega przed pomyłką.
    * **Ograniczenie porównania:** 723 z 823 recenzji validation to zbiór validation zadania PolEmo2.0-IN w benchmarku KLEJ. Według publikacji autorzy HerBERTa wybierali przepis pretrainingu na podstawie wyników na zbiorach validation KLEJ. Ewentualny wpływ działa na korzyść HerBERTa, więc nie zmienia wniosku o braku istotnej przewagi. Szczegóły i zastrzeżenia: README, sekcja „Podejście pretrained”.
    * Przegląd przykładów (poniżej): jedna hipoteza potwierdzona pomiarem (id 5), jedna obalona (wielkie litery, id 262), a dla id 98 przyczyny nie udało się wskazać.

### Przegląd przykładów (HerBERT mean vs TF-IDF, validation)

Przykłady: z każdego z najczęstszych typów zmian między modelami pierwszy przykład (najniższe id). Lista id jest zapisana w `src/pretrained_examples.py`. Identyfikatory to numery wierszy w oficjalnym zbiorze validation. Pełnych tekstów nie publikuję (zasada prywatności z Zadania 1). Pomiary pochodzą z `src/pretrained_examples.py`:
* **pewność** to prawdopodobieństwo przewidzianej klasy z regresji logistycznej (podane w nawiasie);
* **wkład n-gramu TF-IDF** to waga regresji pomnożona przez wartość cechy; dla modelu liniowego daje to dokładny rozkład decyzji na słowa;
* **test usuwania zdań** dla HerBERTa polega na usuwaniu po jednym zdaniu, liczeniu embeddingu od nowa i sprawdzaniu, jak zmienia się predykcja.

Test usuwania zdań to tylko przybliżenie. Usunięcie zdania zmienia też kontekst pozostałych zdań, test nie wychwytuje efektów kilku zdań naraz, a tekst bez zdania nie jest naturalną recenzją.

Średnia pewność modeli w grupach:

| Grupa | n | TF-IDF | HerBERT |
|---|---:|---:|---:|
| oba modele dobrze | 596 | 0,65 | 0,96 |
| pomaga (tylko HerBERT dobrze) | 79 | 0,45 | 0,88 |
| szkodzi (tylko TF-IDF dobrze) | 74 | 0,51 | 0,82 |
| oba modele źle | 74 | 0,47 | 0,87 |

Prawdopodobieństw z dwóch modeli nie porównuję wprost. HerBERT ma 768 gęstych, standaryzowanych cech, więc jego regresja daje dużo „ostrzejsze” rozkłady niż TF-IDF z rzadkimi cechami. W obrębie HerBERTa widać jednak, że jest on bardzo pewny także przy błędach. Formalnej kalibracji (np. krzywej niezawodności) nie liczyłem.

**HerBERT pomaga (TF-IDF źle, HerBERT dobrze):**

| id | Prawda | TF-IDF → HerBERT (pewność) | Treść (skrót) | Hipoteza |
|---|---|---|---|---|
| 92 | `amb` | `plus` (0,70) → `amb` (1,00) | Lekarz chwalony (miłe wizyty, dużo uwagi, profesjonalna opieka), ale poród skończył się komplikacjami i „zostaje jakiś niesmak”. | Wiele słów pozytywnych przeważa w TF-IDF. Negatywny wniosek jest wyrażony bez typowo negatywnego słownictwa („mimo pięknego uśmiechu… niesmak”), więc n-gramy go nie wychwytują. |
| 88 | `amb` | `minus` (0,64) → `amb` (0,62) | Hotel nowy, czysty, dobre spa, a jednocześnie bardzo ostra krytyka kuchni („obrzydlistwo”, „dramat”) i „Overall nie polecam”. | Silne negatywne słowa dominują w TF-IDF. Etykieta `amb` wynika z tego, że różne aspekty są oceniane odmiennie. HerBERT też się waha (`minus` 0,38), więc to raczej trafienie blisko granicy decyzyjnej niż wyraźna przewaga. |
| 28 | `minus` | `amb` (0,42) → `minus` (0,88) | Obsługa „pierwsza liga”, reszta krytyczna (ciasno, drogo, małe pokoje); wniosek: „raczej nie skorzystam”. | Pojedyncza silna pochwała wystarczyła TF-IDF do `amb`, choć z niską pewnością. Wniosek na końcu przesądza o ocenie. |
| 33 | `plus` | `amb` (0,58) → `plus` (0,82) | Pozytywny opis hotelu z jedną drobną uwagą („brakowało mi miejsca na umywalce”). | Ten sam wzorzec co błąd id 3 z Zadania 2: drobna wada nie powinna zmieniać klasy. Tutaj HerBERT ocenia jej wagę poprawnie. |
| 157 | `plus` | `minus` (0,36) → `plus` (0,93) | Recenzja zajęć na uczelni pisana bez polskich znaków, z „Ocena: POLECAM!” i potocznym słownictwem. | Pierwotna hipoteza („słowa bez polskich znaków są nieznane TF-IDF”) okazała się tylko częściowo trafna. W słowniku TF-IDF jest 75% słów tej recenzji (średnio 88%), ale to znane słowa przesądzają: do `minus` pchają „nie” (+0,25, z „nie wiem, czy…”), „ze” (+0,13), „sie” (+0,09), „juz” (+0,09) i „nie wiem” (+0,07), a do `plus` „polecam” (+0,29) i „ocena polecam” (+0,11). TF-IDF nie odróżnia „nie wiem” od krytyki. Nie wiem, dlaczego formy bez polskich znaków mają w train wagę negatywną. Możliwe, że częściej występują w emocjonalnych recenzjach negatywnych, ale tego nie liczyłem. HerBERT opiera się na pozytywnych fragmentach: usunięcie zdania z „POLECAM!” obniża `plus` z 0,93 do 0,51, a zamiana „POLECAM” na „polecam” prawie nic nie zmienia (0,89). |

**HerBERT nie pomaga albo szkodzi (TF-IDF dobrze, HerBERT źle):**

| id | Prawda | TF-IDF → HerBERT (pewność) | Treść (skrót) | Hipoteza |
|---|---|---|---|---|
| 98 | `minus` | `minus` (0,41) → `amb` (0,97) | Rzeczowy opis nieudanego leczenia ortodontycznego z jednym częściowym sukcesem („wyprostowały się, ale…”) i uwagą o niemiłym podejściu. | TF-IDF ma rację z płytkiego powodu: największy wkład ma samo „nie” (+0,37). Decyzji HerBERTa nie da się przypisać żadnemu zdaniu, bo po usunięciu dowolnego z 9 fragmentów predykcja zostaje `amb` (najniżej 0,84). Decyzja wynika więc z tekstu jako całości, czego test usuwania po jednym zdaniu z założenia nie wychwyci. Możliwe wyjaśnienia, których nie umiem rozstrzygnąć: (1) spokojny, rzeczowy ton bez emocjonalnych słów, jeśli w train recenzje `minus` są zwykle bardziej emocjonalne; (2) budowa „zaleta, ale wada” typowa dla `amb`, choć usunięcie tego zdania obniża `amb` tylko o 0,09; (3) mean pooling, w którym krótkie zdania krytyczne „giną” w średniej. Ten typ błędu (`minus` → `amb`) jest najczęstszą stratą HerBERTa (26 przypadków). |
| 5 | `plus` | `plus` (0,65) → `amb` (0,51) | Lekarka bardzo miła, ale „na razie wystawiam dobry, bo nie wiem, jakie będą efekty”. | Hipoteza potwierdzona pomiarem: usunięcie zdania z zastrzeżeniem zmienia predykcję na `plus` z pewnością 1,00. Usuwanie zdań pozytywnych działa odwrotnie i wzmacnia `amb`. To przypadek graniczny także dla człowieka, bo autorka sama zaznacza, że ocena jest tymczasowa (`amb` 0,51 wobec `plus` 0,49). |
| 65 | `amb` | `amb` (0,54) → `minus` (0,98) | Telefon: długa lista wad i jedna zaleta (wytrzymały ekran), „dla niewymagających wystarczający”. | Graniczny treściowo (jedna zaleta wobec wielu wad), ale nie dla modelu: HerBERT jest pewny `minus` na 0,98. Możliwa przyczyna: recenzje produktów to mała część danych (medycyna i hotele to ok. 85% zbioru), więc przykładów `amb` z tej domeny jest mało. Nie da się tego sprawdzić bezpośrednio, bo wariant `all_text` nie ma etykiety domeny, a ręczne przypisywanie domen byłoby zgadywaniem. |
| 23 | `amb` | `amb` (0,74) → `plus` (0,72) | Hotel „generalnie ok”, kilka zalet i kilka drobnych wad, „biznesowo mogę polecić”. | Graniczny między `amb` a `plus`, a model ma umiarkowaną pewność (`amb` 0,28). Końcowe „mogę polecić” mogło przesądzić, ale tego przykładu nie testowałem usuwaniem zdań. |
| 262 | `minus` | `minus` (0,57) → `plus` (0,63) | Ironia: „Pani dr jest miła i to by było na tyle”, brak poprawy po latach leczenia, „Generalnie NIE POLECAM”. | Hipoteza o wielkich literach się nie potwierdziła. Tokenizer dzieli „NIE POLECAM” na nietypowe kawałki (`NIE`, `PO`, `LE`, `C`, `AM`), ale zamiana na małe litery nie pomaga (`plus` 0,63 → 0,57). Usunięcie „NIE POLECAM” wzmacnia `plus`, więc HerBERT odczytuje to zdanie jako negatywne. Hipoteza o ironii zgadza się z pomiarem, bo usunięcie zdania ironicznego zmienia predykcję na `minus` (0,77). Nie jest to jednak jedyne wyjaśnienie: usunięcie zdania o „dziwnych” informacjach albo o zastrzeżeniach do kompetencji także daje `minus` (0,81 i 0,75). Tekst leży więc blisko granicy decyzyjnej. Nie umiem wyjaśnić, dlaczego recenzja z trzema krytycznymi zdaniami w ogóle trafiła w pobliże `plus`. Możliwe, że uprzejme sformułowania („Pani dr”, „jest miła”, „z uśmiechem”) są w recenzjach lekarzy silnie związane z `plus`, ale sprawdzenie wymagałoby porównania wielu recenzji o podobnej formie. |

Wspólny wzorzec: HerBERT poprawia przypadki, w których TF-IDF myli się przez pojedyncze słowa wyrwane z kontekstu („nie wiem”, jedna pochwała, jedna drobna wada). Traci tam, gdzie recenzja jednoznaczna zawiera zastrzeżenie albo jest napisana spokojnym, wyważonym tonem. Wtedy przesuwa ją do `amb`, często z bardzo wysoką pewnością. Jedna hipoteza została potwierdzona pomiarem (id 5), jedna obalona (wielkie litery, id 262), a dla id 98 przyczyny nie udało się wskazać.

## Wpis: Zamrożony HerBERT-base, wektor `<s>` (CLS) + LogisticRegression (ablacja reprezentacji)

* Data: 2026-12-16
* Zadanie: 3
* Poziom (A, B albo C): B (ablacja)
* Cel albo hipoteza: sprawdzić, jak bardzo wynik zależy od sposobu uzyskania wektora tekstu. Źródła modelu nie zalecają żadnego poolingu, a wariant `<s>` jest popularną alternatywą.
* Reprezentacja i preprocessing: jak w poprzednim wpisie, ale zamiast średniej brany jest wektor pierwszego tokenu (`<s>`) z ostatniej warstwy. Nie używam warstwy `pooler`, bo źródła nie opisują, czy była trenowana.
* Model i hiperparametry: identyczne jak w wariancie głównym.
* Co jest zamrożone, a co trenowane: jak w wariancie głównym (te same embeddingi z jednego przebiegu).
* Sposób wyboru hiperparametrów: brak strojenia. Wariant nie był brany pod uwagę jako kandydat do wyboru, bo wariant główny ustaliłem wcześniej.
* Seed: 2026
* Wynik na validation (metryka główna i pomocnicze): Macro-F1 = **0,7441** (95% CI z bootstrapu: 0,7174–0,7708); accuracy = 0,7424. F1: `zero` 0,958, `minus` 0,780, `plus` 0,756, `amb` 0,482. Różnica vs TF-IDF: −0,0652 (95% CI z bootstrapu sparowanego: −0,0983…−0,0338).
* Koszt (czas, sprzęt, pamięć): te same embeddingi co w wariancie głównym; LogReg 0,3 s na CPU.
* Pliki z wynikami w `results/`: `validation/herbert_cls_logreg_metrics.json`, `validation/herbert_cls_logreg_predictions.csv`
* Commit: commit z tagiem `task-3`
* Wnioski: wektor `<s>` bez fine-tuningu jest wyraźnie gorszy od mean pooling i od TF-IDF, a przedział ufności różnicy w całości leży poniżej zera. Sposób poolingu w zamrożonym enkoderze ma więc większy wpływ na wynik niż różnica między HerBERTem (mean) a TF-IDF.
