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
