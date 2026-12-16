# Projekt końcowy ZUM 2026/2027

To repozytorium rozwijasz przez cały semestr. Górna część tego pliku mówi, jak pracować. Dolna część to dokumentacja Twojego projektu, którą uzupełniasz w kolejnych zadaniach.

## Jak pracować z tym repozytorium

### Co robisz

Przeprowadzasz jeden wiarygodny eksperyment nadzorowanej klasyfikacji jednolabelowej. Każdy przykład ma dokładnie jedną klasę docelową. Pracujesz na tekście, obrazie, audio albo danych multimodalnych. Projekt jest indywidualny.

Projekt ma trzy poziomy:
1. **Poziom A. Punkt odniesienia.** Prosty, sensowny baseline.
2. **Poziom B. Podejście pretrained.** Co najmniej jedno podejście pretrained. Dobrym pierwszym krokiem jest zamrożony encoder i prosty klasyfikator. Fine tuning nie jest obowiązkowy.
3. **Poziom C. Jedno uzasadnione rozszerzenie.** Odpowiada na to samo pytanie projektu i nie zmienia zmiennej docelowej ani problemu klasyfikacyjnego.

Pełne zasady są w pliku [PROJECT_RULES.md](PROJECT_RULES.md). Przeczytaj je przed zgłoszeniem tematu.

### Od czego zacząć

1. Utwórz własne repozytorium z tego szablonu: wybierz „Use this template”, a następnie „Create a new repository”.
2. Nazwij repozytorium `ZUM_2026_ImięNazwisko`.
3. Repozytorium może być publiczne albo prywatne. Jeśli jest prywatne, dodaj konto prowadzącej wskazane na platformie kursu. Jeśli Twoje dane zawierają informacje osobowe albo wrażliwe, przeczytaj najpierw zasadę o prywatności w [zasadach projektu](PROJECT_RULES.md).
4. Przeczytaj [instrukcję zgłoszenia tematu](assignments/00_topic_submission.md) i zgłoś temat.

### Kolejność i terminy

Wszystkie terminy przypadają w niedzielę o godzinie 23:59. Wszystko oddajesz na platformie kursu.

| Etap | Instrukcja | Termin | Punkty | Co oddajesz |
|---|---|---|---|---|
| Zgłoszenie tematu | [00_topic_submission.md](assignments/00_topic_submission.md) | 18 października 2026 | 0, obowiązkowe | wypełniony szablon zgłoszenia |
| Zadanie 1 | [01_data_and_protocol.md](assignments/01_data_and_protocol.md) | 8 listopada 2026 | 15 | link do repozytorium i tag `task-1` |
| Akceptacja artykułu spoza listy | [scientific_paper_review.md](assignments/scientific_paper_review.md) | 22 listopada 2026 | 0, obowiązkowe dla źródeł spoza listy | pełny opis bibliograficzny oraz DOI albo oficjalny link |
| Zadanie 2 | [02_baseline.md](assignments/02_baseline.md) | 29 listopada 2026 | 15 | link i tag `task-2` |
| Artykuł naukowy | [scientific_paper_review.md](assignments/scientific_paper_review.md) | 6 grudnia 2026 | 10, poza projektem | plik PDF albo Markdown |
| Zadanie 3 | [03_pretrained.md](assignments/03_pretrained.md) | 20 grudnia 2026 | 20 | link i tag `task-3` |
| Zadanie 4 | [04_extension.md](assignments/04_extension.md) | 17 stycznia 2027 | 20 | link i tag `task-4` |
| Zadanie 5 | [05_final_evaluation.md](assignments/05_final_evaluation.md) | 31 stycznia 2027 | 30 | link oraz tagi `final-freeze` i `task-5` |

Projekt jest wart 100 punktów. Artykuł jest osobnym zadaniem za 10 punktów.

### Final test w skrócie

1. Final test wydzielasz w Zadaniu 1 i od razu go zamrażasz.
2. Do końca Zadania 4 nie uruchamiasz na nim żadnego modelu. Wszystkie porównania i wybór systemu robisz na validation.
3. W Zadaniu 5 wybierasz dokładnie jeden finalny system, zapisujesz go w `final_system.md` i tworzysz tag `final-freeze`.
4. Nie trenujesz systemu ponownie na `train + validation` ani na żadnym większym zbiorze.
5. Dopiero potem uruchamiasz final test, jeden raz, tylko dla tego systemu. Wynik testu nie może zmienić systemu.

Szczegóły są w [zasadach projektu](PROJECT_RULES.md), w części „Zasady final test”.

### Tagi Git

Każde oddanie wskazuje commit oznaczony tagiem. Oceniamy stan repozytorium z tego commita.

```bash
git add .
git commit -m "Zadanie 1: protokół i podział danych"
git tag -a task-1 -m "Zadanie 1"
git push origin main
git push origin task-1
```

Polecenie `git ls-remote --tags origin` pokazuje, czy tag jest już na GitHub. Tag możesz też utworzyć na stronie GitHub w zakładce Releases. Nie przesuwaj i nie usuwaj tagów po oddaniu.

### Gdzie co zapisujesz

| Miejsce | Co tam trafia |
|---|---|
| `README.md`, część dolna | dokumentacja projektu |
| `notebooks/` | notebooki kolejnych etapów |
| `src/` | kod wspólny dla notebooków (opcjonalnie) |
| `splits/` | identyfikatory przykładów train, validation i final test ([opis formatu](splits/README.md)) |
| `results/` | metryki i predykcje na validation, dziennik eksperymentów, wynik final test (dopiero po `final-freeze`); [opis układu](results/README.md) |
| `final_system.md` | zapis finalnego systemu (Zadanie 5); [szablon](templates/final_system_template.md) |
| `data/sample/` | mała próbka danych, jeśli licencja i zasady prywatności na to pozwalają |
| `templates/` | szablony do skopiowania |

### Czego nie wrzucasz

* pełnych zbiorów danych;
* dużych wag modeli i checkpointów (przechowujesz je poza repozytorium i opisujesz, gdzie są);
* danych, próbek ani identyfikatorów umożliwiających identyfikację osób;
* haseł, tokenów i kluczy API;
* plików tymczasowych środowiska.

Plik `.gitignore` blokuje typowe przypadki, ale to Ty odpowiadasz za zawartość repozytorium.

### Jak oceniamy

Liczy się poprawność metodologiczna, uzasadnienie decyzji i jakość analizy. Wysokość wyniku nie jest sama w sobie kryterium. Projekt z niższym F1, wykonany poprawnie i dobrze przeanalizowany, może dostać więcej punktów niż projekt z bardzo wysokim wynikiem uzyskanym przy wycieku danych. Kryteria każdego zadania są w jego instrukcji, a rubryka ogólna w [zasadach projektu](PROJECT_RULES.md).

---

# Dokumentacja projektu

Uzupełniaj sekcje w zadaniach podanych w nawiasach. Zastępuj teksty w nawiasach kwadratowych.

## Informacje ogólne

* Tytuł: Klasyfikacja wydźwięku polskich recenzji (PolEmo 2.0): TF-IDF a zamrożony enkoder HerBERT
* Autor: Kamil Kowalczyk
* Modalność: tekst (język polski)
* Problem klasyfikacji: wydźwięk całej recenzji, 4 klasy: `minus`, `plus`, `amb`, `zero`

## Problem i pytanie eksperymentalne (Zadanie 1)

* **Problem klasyfikacji:** nadzorowana klasyfikacja jednolabelowa tekstu w języku polskim. Każdą recenzję przypisujemy do dokładnie jednej z 4 klas wydźwięku: `minus` (negatywna), `plus` (pozytywna), `amb` (ambiwalentna) albo `zero` (neutralna).
* **Pytanie eksperymentalne:** czy polski model pretrenowany HerBERT (`allegro/herbert-base-cased`) z zamrożonym enkoderem uzyska wyższe Macro-F1 na zbiorze validation niż klasyczny baseline TF-IDF z regresją logistyczną? Czy największa przewaga HerBERTa ujawni się w najtrudniejszej klasie `amb` (recenzje ambiwalentne)?

### Jednostka generalizacji

* **Jednostka generalizacji:** pojedyncza recenzja.
* **Uzasadnienie i przyszłe dane:** model ma działać na nowych, niezależnych recenzjach konsumenckich w języku polskim z tych samych domen (medycyna, hotele, produkty, uczelnie).
* **Ograniczenie jednostki:** PolEmo 2.0 nie zawiera identyfikatorów autorów recenzji ani ocenianych obiektów (np. konkretnego hotelu lub lekarza). Z tego powodu podział grupowy według autorów nie jest możliwy. Klasyfikacja odbywa się na poziomie pojedynczego dokumentu, a brak identyfikatorów autorów opisuję jako ograniczenie projektu.

## Dane i licencja (Zadanie 1)

* **Źródło danych:** zbiór **PolEmo 2.0** (`clarin-pl/polemo2-official`, wariant `all_text`) udostępniony przez CLARIN-PL na platformie [Hugging Face](https://huggingface.co/datasets/clarin-pl/polemo2-official). Oryginał: [repozytorium CLARIN-PL](https://clarin-pl.eu/dspace/handle/11321/710).
* **Publikacja:** Kocoń J., Miłkowski P., Zaśko-Zielińska M. (2019). *Multi-Level Sentiment Analysis of PolEmo 2.0: Extended Corpus of Multi-Domain Consumer Reviews.* CoNLL 2019, s. 980–991. DOI: [10.18653/v1/K19-1092](https://doi.org/10.18653/v1/K19-1092).
* **Sposób pobrania:** dane pobiera automatycznie skrypt [`src/audit_and_split.py`](src/audit_and_split.py). Oficjalny skrypt ładujący zbioru nie działa z biblioteką `datasets` w wersji 4 i nowszej, dlatego używam automatycznej konwersji do Parquet (`refs/convert/parquet`) przypiętej do commita `b2ced85046c77edf649d6ac991cc0ef5b8bca13c`.
* **Sposób oznaczenia etykiet:** ręczna anotacja ekspercka na poziomie całych dokumentów (oraz zdań) w schemacie 2+1: dwóch anotatorów i superanotator rozstrzygający niezgodności. Autorzy raportują zgodność (Positive Specific Agreement) 0,91 dla tekstów.
* **Licencja:** CC BY-NC-SA 4.0 (użycie niekomercyjne, z uznaniem autorstwa, na tych samych warunkach). Karta zbioru jest niespójna: treść podaje CC BY-NC-SA 4.0, metadane `cc-by-sa-4.0`, a skrypt ładujący `CC-BY-4.0`. Przyjmuję najbardziej restrykcyjną z nich. Projekt ma charakter edukacyjny i niekomercyjny.
* **Ochrona prywatności:** teksty recenzji zawierają wzmianki o osobach trzecich (np. nazwiska lekarzy, profesorów). Dlatego surowe teksty recenzji nie są commitowane do publicznego repozytorium GitHub. Katalog `splits/` zawiera wyłącznie pliki z indeksami: `train_ids.csv`, `validation_ids.csv`, `test_ids.csv`.
* **Znane ograniczenia:** brak metadanych o autorze, ocenianym obiekcie i dacie. Około 85% recenzji pochodzi z domen medycyny i hoteli. Tekst jest wstępnie stokenizowany (spacje przed interpunkcją).

## Protokół (Zadanie 1)

### Audyt danych

Łączny rozmiar zbioru wynosi **8 216 przykładów**. Audyt wykonuje skrypt `src/audit_and_split.py`.

| Zbiór | Liczba przykładów | Liczba niezależnych jednostek | Udział % | `minus` % | `plus` % | `amb` % | `zero` % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **train** | 6 573 | 6 573 | 80,0% | 37,6% | 27,7% | 19,9% | 14,8% |
| **validation** | 823 | 823 | 10,0% | 36,9% | 28,7% | 18,8% | 15,6% |
| **final test** | 820 | 820 | 10,0% | 41,3% | 27,7% | 16,6% | 14,4% |

* **Braki danych:** brakujące wartości (`text` / `label`): 0. Puste teksty po usunięciu spacji: 0.
* **Statystyki długości tekstu:** średnia długość recenzji wynosi 133,5 słowa w `train`, 130,7 w `validation` i 128,8 w `test`. Mediana dla całego zbioru wynosi 119 słów, minimum 1 słowo, maksimum 987 słów.
* **Limit długości HerBERTa:** model HerBERT ma limit 512 tokenów. Teksty przekraczające ten limit będą przycinane (*truncation*). Udział przyciętych tekstów zmierzyłem w Zadaniu 3: 0,94% w train i 0,73% w validation (sekcja „Podejście pretrained”).
* **Audyt duplikatów:**
    * **Dokładne duplikaty** (*exact duplicates*): 0 wierszy w całym zbiorze.
    * **Prawie-duplikaty** (*near-duplicates*, po normalizacji: małe litery, bez interpunkcji i nadmiarowych spacji): 1 grupa (2 przykłady) przekraczająca granicę podziału między `train` (id 3179) a `test` (id 160). Oba przykłady mają tę samą etykietę `zero`.

**Liczba niezależnych jednostek i stabilność estymaty.** Jednostką jest recenzja, więc liczba jednostek równa się liczbie przykładów. Recenzje tego samego autora lub obiektu nie są jednak w pełni niezależne, a zbiór nie pozwala tego sprawdzić. Faktyczna liczba niezależnych jednostek może więc być mniejsza. Validation i test mają po około 820 recenzji, ale klasy `amb` i `zero` liczą w nich tylko 118–155 przykładów. F1 tych klas, a przez to Macro-F1, może się więc wahać o kilka punktów procentowych. Wyniki na validation będę raportować z przedziałami ufności z bootstrapu, a małych różnic między modelami nie będę interpretować jako przewagi.

### Analiza wycieku danych (Data Leakage)

1. **Prawie-duplikaty:** pojedyncza para prawie-duplikatów przekraczająca granicę `train`–`test` została odnotowana w audycie. Oficjalny podział PolEmo 2.0 jest zamrożony, więc nie modyfikuję ręcznie zbiorów i traktuję tę parę jako zmierzone ograniczenie zbioru źródłowego. Dotyczy 1 z 820 przykładów testowych (0,12%).
2. **Ten sam autor lub obiekt po obu stronach podziału:** recenzje tego samego hotelu, lekarza albo produktu mogą trafić do różnych zbiorów, a model może zapamiętać nazwy własne skorelowane z wydźwiękiem. Bez metadanych nie da się temu zapobiec. Opisuję to jako ograniczenie, a w analizie błędów sprawdzę, czy model opiera się na nazwach własnych.
3. **Brak przecieku TF-IDF:** transformacja TF-IDF oraz dopasowanie słownika i wag IDF (`fit`) będą wykonywane wyłącznie na zbiorze treningowym, w ramach `Pipeline` scikit-learn.
4. **Brak przecieku preprocessingu:** standaryzacja cech (np. `StandardScaler` na embeddingach HerBERTa) i czyszczenie danych będą dopasowywane wyłącznie na statystykach ze zbioru treningowego.
5. **Zamrożenie zbioru testowego:** zbiór final test (`test_ids.csv`) zostaje zamrożony na etapie Zadania 1 i nie będzie używany do trenowania, selekcji modeli ani strojenia hiperparametrów. Do tego służy wyłącznie validation.
6. **Wiedza z pretreningu:** HerBERT był trenowany na dużych polskich korpusach internetowych, które mogły zawierać te same recenzje. Tego nie da się wykluczyć, więc opisuję to jako ograniczenie porównania.

### Podział, metryki i losowość

* **Podział:** oficjalny podział autorów zbioru (train / validation / test, ok. 80/10/10%), bez zmian. Dzięki temu wyniki są porównywalne z literaturą. Rozkład klas w zbiorach jest zbliżony, a podział grupowy nie jest możliwy z powodu braku identyfikatorów autorów.
* **Metryka główna:** **Macro-F1**. Uwzględnia nierównowagę klas i daje równą wagę każdej klasie, w tym najtrudniejszej klasie `amb`. Jest też metryką zalecaną w karcie zbioru.
* **Metryki pomocnicze:** accuracy, F1 dla poszczególnych klas oraz macierz pomyłek (*confusion matrix*).
* **Ziarno losowości (seed):** `RANDOM_STATE = 2026`. Sam podział jest oficjalny i nie zawiera losowości. Seed stosuję we wszystkich modelach i wszędzie, gdzie występuje losowość (losowanie przykładów, bootstrap, `numpy`, `torch`).
* **Final test:** zamrożony w commicie z tagiem `task-1`, identyfikatory w `splits/` (kolumna `id` = numer wiersza w oficjalnym zbiorze). Jeśli podział był później poprawiany, podaj commit poprawionej wersji i opisz zmianę w dzienniku zmian.

## Wyniki (Zadania 2 do 5)

Wyniki na validation:

| Podejście | Zadanie | Metryka główna | Metryki pomocnicze | Czas i sprzęt | Uwagi |
|---|---|---|---|---|---|
| Trivial baseline: `DummyClassifier(most_frequent)` | 2 | Macro-F1 0,1349 (95% CI 0,126–0,144) | accuracy 0,3694; F1: `minus` 0,540, pozostałe 0 | < 0,01 s; CPU Apple Silicon (arm64), macOS | zawsze przewiduje `minus` |
| Baseline (poziom A): TF-IDF (1–2-gramy) + `LogisticRegression` | 2 | Macro-F1 **0,8093** (95% CI 0,785–0,836) | accuracy 0,8141; F1: `zero` 0,958, `minus` 0,861, `plus` 0,820, `amb` **0,598** | 1,6 s; CPU Apple Silicon (arm64), macOS | 84% błędów dotyczy klasy `amb`; bez strojenia hiperparametrów |
| Podejście pretrained (poziom B): zamrożony HerBERT-base, mean pooling + `LogisticRegression` | 3 | Macro-F1 **0,8215** (95% CI 0,798–0,846); różnica vs TF-IDF **+0,012** (95% CI −0,017…+0,042) | accuracy 0,8202; F1: `zero` 0,988, `minus` 0,862, `plus` 0,837, `amb` **0,598** | ekstrakcja 47,5 s (train) + 6,1 s (validation) na GPU Apple M4 Pro (MPS); LogReg 0,5 s | wariant główny, ustalony przed uruchomieniem; różnica w granicach niepewności |
| Ablacja reprezentacji: zamrożony HerBERT-base, wektor `<s>` (CLS) + `LogisticRegression` | 3 | Macro-F1 0,7441 (95% CI 0,717–0,771); różnica vs TF-IDF −0,065 (95% CI −0,098…−0,034) | accuracy 0,7424; F1 `amb` 0,482 | te same embeddingi; LogReg 0,3 s | wyraźnie gorszy od mean pooling i od TF-IDF |
| Rozszerzenie | 4 | | | | |

CI to 95% przedział ufności z bootstrapu (1000 powtórzeń, seed 2026) po przykładach validation. CI różnicy vs TF-IDF to bootstrap sparowany: oba modele oceniane na tych samych losowaniach. Szczegóły, macierze pomyłek i przegląd błędów: [`results/experiment_log.md`](results/experiment_log.md). Metryki i predykcje: [`results/validation/`](results/validation/).

### Macierz pomyłek i analiza błędów (Zadanie 2)

Macierz pomyłek baseline'u TF-IDF + LogReg na validation (wiersze: prawdziwa klasa, kolumny: predykcja):

| | `zero` | `minus` | `plus` | `amb` |
|---|---:|---:|---:|---:|
| **`zero`** | 126 | 2 | 0 | 0 |
| **`minus`** | 3 | 264 | 3 | 34 |
| **`plus`** | 5 | 11 | 184 | 36 |
| **`amb`** | 1 | 32 | 26 | 96 |

Model myli się w 153 z 823 przykładów. Przegląd błędów pokazuje ograniczenia reprezentacji n-gramowej:
1. **Trudność z klasą ambiwalentną (`amb`):** F1 dla `amb` wynosi tylko **0,598**, a dla pozostałych klas 0,82–0,96. Aż 129 ze 153 błędów (84%) dotyczy `amb` jako klasy prawdziwej albo przewidywanej, a pomyłek między `minus` i `plus` jest tylko 14. Model dobrze rozpoznaje polaryzację, ale gubi się, gdy recenzja zawiera jednocześnie cechy pozytywne i negatywne (np. zachwyt nad obsługą i drobne uwagi o meblach, id 3), i nie bierze pod uwagę ich proporcji (lista wielu wad i kilku zalet, id 9).
2. **Koncesje i ironia:** sformułowania typu „lokalizacja nie najgorsza”, „niby czyste” czy „polecam poszukać czegoś innego” wnoszą leksykalne cechy pozytywne, przez co jednoznacznie negatywna recenzja trafia do `amb` (id 7).
3. **Wydźwięk wobec różnych obiektów:** narzekanie autorki na własną sytuację materialną w recenzji chwalącej lekarkę prowadzi do predykcji `minus` zamiast `plus` (id 24).

Wspólna przyczyna: TF-IDF widzi, jakie słowa występują, ale nie widzi ich kolejności, zakresu ani wagi w całym tekście. To uzasadnia sprawdzenie w Zadaniu 3, czy kontekstowy enkoder HerBERT poprawi wynik właśnie w klasie `amb`. Hipotezy dla poszczególnych przykładów: [`results/experiment_log.md`](results/experiment_log.md).

## Podejście pretrained (Zadanie 3)

Kod: [`src/pretrained.py`](src/pretrained.py). Wyniki: `results/validation/herbert_mean_logreg_*` (wariant główny) i `results/validation/herbert_cls_logreg_*` (ablacja).

### Model: HerBERT-base (`allegro/herbert-base-cased`)

Źródła: [model card na Hugging Face](https://huggingface.co/allegro/herbert-base-cased), pliki `config.json` i `tokenizer_config.json` z tego samego repozytorium oraz publikacja: Mroczkowski R., Rybak P., Wróblewska A., Gawlik I. (2021). *HerBERT: Efficiently Pretrained Transformer-based Language Model for Polish.* BSNLP 2021, s. 1–10. [ACL Anthology 2021.bsnlp-1.1](https://aclanthology.org/2021.bsnlp-1.1/). Poniżej podaję tylko to, co jest w tych źródłach. Czego tam nie ma, opisuję w osobnej liście „Czego źródła nie podają”.

* **Wersja:** commit `50e33e0567be0c0b313832314c586e3df0dc2297` (ostatnia zmiana 2022-06-09), przypięty w kodzie (`MODEL_REVISION`). Wagi pochodzą z pliku `pytorch_model.bin` (ok. 654 MB) z tego commita. Biblioteka `transformers` 5.x pobiera dodatkowo w tle plik `model.safetensors` z automatycznej konwersji (otwarty PR nr 2 w repozytorium modelu). Sprawdziłem, że wszystkie 208 tensorów w obu plikach są identyczne i że wczytany model jest zgodny z plikiem `.bin`, więc ta różnica nie wpływa na wyniki.
* **Cel pretrainingu (pretraining objective):** według publikacji (rozdz. 3.2 i 5) suma dwóch strat: L = L_MLM + α·L_SSO.
    * **MLM (Masked Language Modelling)** w wersji z maskowaniem całych słów: maskowane są ciągi kolejnych tokenów należących do jednego słowa, a nie pojedyncze (pod)tokeny. Model card mówi o „dynamic masking of whole words”.
    * **SSO (Sentence Structural Objective)** zastępuje NSP z oryginalnego BERT. Według publikacji polega na rozróżnianiu, czy drugie zdanie jest zdaniem poprzednim, następnym czy losowym. Dla finalnego HerBERTa waga SSO wynosi α = 0,1.
* **Inicjalizacja:** z wag XLM-RoBERTa. Osadzenia tokenów przeniesiono z innego słownika: kopiowano te, które występują w obu słownikach, a pozostałe uśredniano z osadzeń podtokenów (rozdz. 3.2).
* **Dane pretrainingowe:** korpus „Large”, 8 599 mln tokenów i 21,3 mln dokumentów (tabela 1 publikacji):

  | Korpus | Tokeny | Dokumenty |
  |---|---:|---:|
  | CCNet Middle (z Common Crawl) | 3 243 mln | 7,9 mln |
  | CCNet Head (z Common Crawl) | 2 641 mln | 7,0 mln |
  | Narodowy Korpus Języka Polskiego (NKJP) | 1 357 mln | 3,9 mln |
  | Open Subtitles | 1 056 mln | 1,1 mln |
  | Wikipedia | 260 mln | 1,4 mln |
  | Wolne Lektury | 41 mln | 5,5 tys. |
* **Trening:** 50 tys. iteracji, batch 2560, Adam (β1 = 0,9, β2 = 0,999, ε = 10⁻⁸), liniowy spadek learning rate ze szczytem 3·10⁻⁴, 500 iteracji rozgrzewki, BPE-Dropout 10% w tokenizerze (rozdz. 5).
* **Architektura:** enkoder Transformer w architekturze BERT-base: 12 warstw, 12 głów uwagi, wymiar ukryty 768 (publikacja, rozdz. 3.2; `config.json`: `intermediate_size` 3072, `vocab_size` 50 000). Wczytany model (`BertModel`) ma **124 442 880 parametrów**.
* **Tokenizer:** BPE ze słownikiem 50 tys. tokenów, z zachowaniem wielkości liter (*cased*). Według publikacji trenowany na ręcznie anotowanej części NKJP i na Wikipedii. Format wejścia: `<s> … </s>`.
* **Licencja wag:** CC BY 4.0 (model card). Publikacja nie wspomina o licencji.
* **Limit długości wejścia:** `tokenizer_config.json` podaje `model_max_length = 512`, a `config.json` `max_position_embeddings = 514`. Stosuję limit 512 tokenów razem z `<s>` i `</s>`.

**Czego źródła nie podają.** Tych informacji nie uzupełniam własnymi założeniami. Przy każdej opisuję, dlaczego jej brak ma znaczenie i czy dało się go sprawdzić pośrednio.
1. **Długość sekwencji w pretrainingu.** Wartość 512 pochodzi wyłącznie z `tokenizer_config.json`. Model card i publikacja nie podają, na jak długich fragmentach uczono model. Ma to znaczenie, bo enkoder dobrze zna tylko pozycje widziane w treningu. Na przykład oryginalny BERT (Devlin et al., 2019) większość kroków trenował na sekwencjach 128 tokenów. Nie zakładam, że HerBERT postępował tak samo. Mediana długości recenzji to 145 tokenów, więc około połowa tekstów wychodzi poza 128 tokenów. Sprawdzenie pośrednie (`src/pretrained_examples.py`): HerBERT wygrywa tylko dla tekstów ≤ 128 tokenów (Macro-F1 0,803 wobec 0,728; różnica +0,076, 95% CI +0,015…+0,143, n = 343). Dla 129–256 tokenów (n = 391) i dla > 256 tokenów (n = 89) różnica jest bliska zera (−0,012 i +0,010), a przedziały ufności obejmują zero. Nie przypisuję tego pozycjom, bo dłuższe recenzje różnią się też treścią. Grupy długości wybrałem dopiero po zobaczeniu wyników, więc to analiza eksploracyjna, a nie dowód.
2. **Odsetek maskowanych tokenów w MLM.** Publikacja pisze tylko, że „pozostałe parametry są takie jak w oryginalnym BERT”. Nie przepisuję liczby z BERT, bo HerBERT maskuje całe słowa, więc ta sama wartość oznaczałaby inne maskowanie. Na mój eksperyment wpływa to tylko pośrednio, przez zamrożone wagi, i nie da się tego oddzielić od innych decyzji bez ponownego pretrainingu.
3. **Dekontaminacja danych pretrainingowych.** Publikacja nie podaje, czy z danych usunięto teksty zbiorów ewaluacyjnych, ani z którego zrzutu Common Crawl pochodzi CCNet. Recenzje z PolEmo 2.0 mogły więc być w danych pretrainingowych. Nie byłby to wyciek etykiet, bo MLM nie widzi etykiet. Model mógł jednak „znać” teksty z validation, co zawyżałoby jego wynik. Bez dokładnego zrzutu CCNet nie da się tego sprawdzić. Ewentualny błąd działa na korzyść HerBERTa, więc wniosek o braku istotnej przewagi nad TF-IDF pozostaje w mocy.
4. **Zalecany sposób poolingu.** Model card pokazuje tylko surowe wyjście modelu, więc wybór poolingu był moją decyzją (mean pooling, ustalony przed uruchomieniem). Ablacja pokazuje, że ta decyzja ma duże znaczenie (`<s>`: 0,744, mean: 0,822). Wynik „zamrożonego HerBERTa” zależy więc od czegoś, czego autorzy nie opisali.
5. **Trening warstwy `pooler`.** Checkpoint zawiera wagi `pooler` oraz głowy MLM (`cls.predictions.*`) i SSO (`cls.sso.*`), ale źródła nie opisują, czy SSO korzysta z `pooler`. W oryginalnym BERT `pooler` był uczony przez zadanie NSP, którego HerBERT nie ma. Obecność wag nie oznacza, że były trenowane, więc wyniku na `pooler` nie umiałbym zinterpretować. Dlatego tej warstwy nie używam.
6. **Sprzęt i czas pretrainingu.** Podana jest tylko skala (50 tys. iteracji, batch 2560). Tabela kosztów niżej obejmuje więc tylko moje użycie modelu, bez jednorazowego kosztu pretrainingu.
7. **Licencje korpusów a licencja wag.** Wagi mają licencję CC BY 4.0, ale korpusy (Common Crawl, Open Subtitles) mają własne warunki, a model card nie wyjaśnia ich relacji. W projekcie edukacyjnym i niekomercyjnym opieram się na licencji z model card. Użycie komercyjne wymagałoby osobnej analizy.

**PolEmo w benchmarku KLEJ.** Autorzy oceniają HerBERTa na benchmarku KLEJ, który zawiera zadania PolEmo2.0-IN i PolEmo2.0-OUT. Według rozdz. 4.1 publikacji przepis pretrainingu (inicjalizacja, waga SSO, korpus, BPE-Dropout, długość treningu) wybierali na podstawie średniego wyniku na zbiorach validation KLEJ. Sprawdziłem w `src/pretrained_examples.py`, czy moje recenzje występują w aktualnych wersjach tych zbiorów na Hugging Face (dokładne dopasowanie tekstów po normalizacji):

| Zbiór KLEJ | Liczba tekstów | Wspólne z moim train | Wspólne z moim validation |
|---|---:|---:|---:|
| PolEmo2.0-IN train | 5 783 | 5 783 | 0 |
| PolEmo2.0-IN validation | 723 | 0 | **723** |
| PolEmo2.0-IN test | 722 | 1 | 0 |
| PolEmo2.0-OUT validation | 494 | 397 | 43 |
| PolEmo2.0-OUT test | 494 | 393 | 57 |

**723 z 823 recenzji mojego validation (88%) to dokładnie zbiór validation zadania PolEmo2.0-IN.** Jeżeli autorzy używali go w ablacjach, to przepis pretrainingu HerBERTa był wybierany między innymi na podstawie wyników na moich recenzjach validation. Nie da się tego rozstrzygnąć do końca z dwóch powodów:
* publikacja nie wymienia, które sześć zadań KLEJ ma zbiory validation;
* porównuję z dzisiejszą wersją KLEJ, a nie z wersją z 2020 roku.

Wpływ jest prawdopodobnie mały: wybierano między kilkoma przepisami, a różnice w ablacjach wynosiły 0,1–0,5 p.p. średniego wyniku KLEJ (tabele 2–6). Działa jednak na korzyść HerBERTa, tak jak w pkt 3. Wyniki z publikacji (fine-tuning) nie są porównywalne z moimi. Zbioru final test z KLEJ nie porównywałem, bo skrypt go nie wczytuje. Można to zrobić po tagu `final-freeze`.

### Jak uzyskuję reprezentację

1. Tekst recenzji trafia do tokenizera HerBERT bez dodatkowego preprocessingu: bez zamiany na małe litery (model jest *cased*) i bez usuwania stop słów ani interpunkcji, bo kontekstowy enkoder korzysta z całego zdania. Dodawane są tokeny `<s>` i `</s>`.
2. Teksty dłuższe niż 512 tokenów są przycinane od końca (zachowany jest początek recenzji). Udział przyciętych: **62 z 6 573 (0,94%) w train** i **6 z 823 (0,73%) w validation**. Mediana długości to 147 tokenów w train i 145 w validation, 95. percentyl 346 i 348, maksimum 1 213 i 854.
3. Przejście przez zamrożony enkoder i odczyt `last_hidden_state`, czyli wyjścia ostatniej (12.) warstwy: jeden wektor 768-wymiarowy na każdy token.
4. **Wariant główny: mean pooling.** Średnia wektorów ostatniej warstwy po wszystkich tokenach poza paddingiem (maska `attention_mask`), łącznie z `<s>` i `</s>`. Daje jeden wektor 768-wymiarowy na recenzję. Wybrałem go przed uruchomieniem, bo korzysta z informacji o wszystkich tokenach, a źródła nie zalecają żadnego poolingu.
5. **Ablacja: wektor `<s>`** (odpowiednik `[CLS]`), czyli wektor pierwszego tokenu z ostatniej warstwy, bez warstwy `pooler`. Raportuję go jako sprawdzenie wpływu poolingu, a nie jako kandydata wybieranego na validation.
6. Teksty są przetwarzane w batchach po 16, posortowane według długości, z paddingiem do najdłuższego tekstu w batchu. Sortowanie zmienia tylko szybkość: dzięki masce padding nie wpływa na średnią.
7. Na wektorach: `StandardScaler` → `LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000, random_state=2026)`, oba kroki w jednym `Pipeline` dopasowywanym wyłącznie na train.

### Co jest zamrożone, a co trenowane

| Element | Status | Liczba parametrów |
|---|---|---:|
| Tokenizer HerBERT (słownik BPE) | zamrożony | – |
| Enkoder HerBERT: osadzenia, 12 warstw Transformer, `pooler` (nieużywany) | **zamrożony**: `model.eval()` (wyłączony dropout), `torch.no_grad()`, `requires_grad=False`, brak optymalizatora | 124 442 880 (trenowanych: 0) |
| Głowy pretrainingowe MLM i SSO z checkpointu | nie są wczytywane (`BertModel` je pomija) | – |
| `StandardScaler` | uczony na train (średnie i odchylenia 768 cech) | 2 × 768 statystyk |
| `LogisticRegression` | **uczona na train** | 4 × 768 wag + 4 wyrazy wolne = **3 076** |

Embeddingi są deterministyczne. Dwa niezależne przebiegi ekstrakcji dały identyczne wektory (maksymalna różnica 0,0) i identyczne predykcje.

### Uczciwość porównania z baseline

* **To samo:** podział (`splits/`, oficjalny), zbiór oceny (validation, 823 recenzje), metryka główna (Macro-F1) i pomocnicze, ten sam kod ewaluacji (`evaluate()` z `src/baseline.py`), ten sam bootstrap (1000 powtórzeń, seed 2026), ten sam klasyfikator (LogReg, `C=1.0`, `class_weight="balanced"`), ta sama dyscyplina wyboru: **bez strojenia hiperparametrów na validation**.
* **Różnice, których nie da się usunąć albo które są świadome:**
    1. TF-IDF widzi cały tekst, a HerBERT najwyżej 512 tokenów. Dotyczy to 6 recenzji z validation. Na tych 6 tekstach oba modele mają po 4 poprawne predykcje.
    2. TF-IDF zamienia tekst na małe litery, a HerBERT zachowuje wielkość liter. Tokenizer HerBERT dzieli „NIE POLECAM” na nietypowe kawałki (`NIE`, `PO`, `LE`, `C`, `AM`), a „nie polecam” na dwa całe słowa. Sprawdziłem na dwóch przykładach, czy zamiana na małe litery zmienia decyzję HerBERTa. Nie zmienia (id 157 i 262, przegląd przykładów w [`results/experiment_log.md`](results/experiment_log.md)). Dwa przykłady nie wystarczają jednak, by wykluczyć wpływ wielkości liter na cały zbiór.
    3. `max_iter` = 5000 zamiast 1000. Sprawdziłem, że regresja zbiega po 346 iteracjach, a przy `max_iter=1000` nie ma ostrzeżenia o braku zbieżności i predykcje są identyczne. Ta różnica nie ma więc wpływu na wynik.
    4. Przed klasyfikatorem jest `StandardScaler`, uczony tylko na train, czego nie było w baseline: TF-IDF ma już normalizację L2.
    5. HerBERT mógł widzieć teksty z PolEmo w pretrainingu, a jego przepis treningowy mógł być wybierany z użyciem 723 recenzji z mojego validation (benchmark KLEJ, patrz wyżej). Oba efekty, jeśli występują, działają na korzyść HerBERTa.
* **Ablacja `<s>`** była oceniana na validation, ale wariant główny (mean pooling) był ustalony wcześniej. Gdybym wybierał pooling na podstawie tego wyniku, wynik validation dla wybranego wariantu byłby lekko optymistyczny.

### Wynik i odpowiedź na pytanie eksperymentalne

| Klasa | F1 TF-IDF | F1 HerBERT (mean) | Precision TF-IDF → HerBERT | Recall TF-IDF → HerBERT |
|---|---:|---:|---:|---:|
| `zero` | 0,958 | **0,988** | 0,933 → 0,984 | 0,984 → 0,992 |
| `minus` | 0,861 | 0,862 | 0,854 → 0,894 | 0,868 → 0,832 |
| `plus` | 0,820 | **0,837** | 0,864 → 0,858 | 0,780 → 0,818 |
| `amb` | 0,598 | 0,598 | 0,578 → 0,548 | 0,619 → 0,658 |
| **Macro-F1** | 0,8093 | **0,8215** | | |

Macierz pomyłek HerBERT (mean) na validation (wiersze: prawdziwa klasa, kolumny: predykcja):

| | `zero` | `minus` | `plus` | `amb` |
|---|---:|---:|---:|---:|
| **`zero`** | 127 | 1 | 0 | 0 |
| **`minus`** | 0 | 253 | 6 | 45 |
| **`plus`** | 1 | 3 | 193 | 39 |
| **`amb`** | 1 | 26 | 26 | 102 |

1. **Czy HerBERT jest lepszy od TF-IDF?** Macro-F1 jest wyższe o 1,2 p.p., ale 95% CI różnicy z bootstrapu sparowanego (−0,017…+0,042) zawiera zero, a w 21% losowań bootstrapowych różnica była ≤ 0. Na tym validation **nie mam podstaw, by twierdzić, że zamrożony HerBERT jest lepszy**. Wyniki są porównywalne.
2. **Czy przewaga ujawnia się w klasie `amb`?** **Nie.** F1 dla `amb` jest takie samo (0,598). HerBERT częściej przewiduje `amb`, więc recall rośnie (0,62 → 0,66), a precision spada (0,58 → 0,55). Hipoteza z Zadania 1 się nie potwierdziła. Niewielki zysk w Macro-F1 pochodzi z klas `zero` i `plus`.
3. **Struktura błędów:** HerBERT myli się w 148 przykładach, TF-IDF w 153. Pomyłek `minus`↔`plus` jest 9 zamiast 14, ale 137 ze 148 błędów (93%) nadal dotyczy `amb`.
4. **Pooling ma duże znaczenie:** wektor `<s>` bez fine-tuningu daje Macro-F1 0,744, czyli wyraźnie mniej niż mean pooling i TF-IDF (CI różnicy w całości poniżej zera).

### Koszt obliczeniowy

Sprzęt: Apple M4 Pro, 24 GB pamięci współdzielonej, macOS (Darwin 25.6.0). HerBERT liczony na GPU przez PyTorch MPS, a klasyfikatory na CPU.

| | TF-IDF + LogReg | HerBERT (zamrożony) + LogReg |
|---|---|---|
| Pobranie modelu | – | ok. 654 MB wag (`pytorch_model.bin`); `transformers` pobiera dodatkowo ok. 654 MB `model.safetensors` |
| Wczytanie modelu (z dysku) | – | 2,5 s |
| Cechy dla train (6 573 recenzji) | wliczone w 1,6 s poniżej | **47,5 s** (MPS, batch 16) |
| Cechy dla validation (823 recenzji) | nie mierzyłem osobno | 6,1 s (ok. 7,4 ms na recenzję) |
| Trening klasyfikatora | 1,6 s (TF-IDF + LogReg razem) | 0,5 s |
| Wymiar cech | 50 000 (rzadkie) | 768 (gęste) |
| Trenowane parametry | 200 004 (4 × 50 000 + 4) | 3 076 |
| Pamięć | nie mierzyłem w Zadaniu 2 | szczytowe RSS procesu 1 015 MB; pamięć alokowana przez sterownik MPS 2 057 MB |

Podejście pretrained jest około 34 razy droższe przy budowie cech (ok. 54 s wobec 1,6 s) i wymaga pobrania modelu.

**Na samym CPU** (ten sam komputer, 10 wątków PyTorch) ekstrakcja dla validation trwa 13,0 s, czyli około 2 razy dłużej niż na MPS (6,1 s). Ekstrakcji dla train na CPU nie mierzyłem. Jeśli czas rośnie proporcjonalnie do liczby tekstów, wyniósłby około 100 s, ale to **szacunek, a nie pomiar**: długość tekstów w train i validation jest podobna (mediana 147 i 145 tokenów), ale nie identyczna. Nie mierzyłem też czasu w Google Colab ani Kaggle. Tamtejsze GPU i CPU różnią się od Apple M4 Pro, więc nie podaję dla nich liczb.

Embeddingi są zapisywane w `data/embeddings/` (43 MB, poza repozytorium), więc ponowne uruchomienie klasyfikatora trwa kilka sekund.

### Gdzie podejście pretrained pomaga, a gdzie nie

Porównanie poprawności na tych samych 823 recenzjach:

| | HerBERT poprawnie | HerBERT błędnie |
|---|---:|---:|
| **TF-IDF poprawnie** | 596 | 74 |
| **TF-IDF błędnie** | 79 | 74 |

Modele różnią się na 153 recenzjach: 79 poprawia HerBERT, a 74 TF-IDF. Przegląd przykładów (`src/pretrained_examples.py`: pewność modeli, wkład n-gramów TF-IDF, test usuwania zdań) pokazuje:
1. **HerBERT pomaga, gdy pojedyncze słowa mylą TF-IDF:** drobna wada w pozytywnej recenzji (id 33), jedna pochwała w negatywnej (id 28), a także „nie wiem” i formy bez polskich znaków („ze”, „sie”, „juz”), które TF-IDF wiąże z `minus` (id 157). Zysk koncentruje się w krótkich recenzjach (≤ 128 tokenów; analiza eksploracyjna, pkt 1 w „Czego źródła nie podają”).
2. **HerBERT szkodzi, bo przesuwa jednoznaczne recenzje do `amb`:** najczęstsze straty to `minus` → `amb` (26) i `plus` → `amb` (17). Przykład: zastrzeżenie „na razie wystawiam dobry, bo nie wiem, jakie będą efekty” w pozytywnej recenzji. Usunięcie tego jednego zdania zmienia predykcję na `plus` (id 5).
3. **HerBERT jest bardzo pewny także przy błędach:** średnie prawdopodobieństwo przewidzianej klasy wynosi 0,82–0,87 dla błędów i 0,96 dla przykładów, które oba modele klasyfikują poprawnie. Pewność słabo więc ostrzega przed pomyłką. Przykład: recenzja treściowo graniczna, przewidziana jako `minus` z pewnością 0,98 (id 65).
4. **Nie każdy błąd da się wyjaśnić:** hipoteza o wielkich literach („NIE POLECAM”) się nie potwierdziła (id 262), a dla id 98 decyzji nie da się przypisać żadnemu pojedynczemu zdaniu. W TF-IDF każda cecha to konkretne słowo, więc wkład w decyzję jest dokładny. W HerBERCIE każdy z 768 wymiarów miesza informację z całego tekstu. Test usuwania zdań jest tylko przybliżeniem, bo usunięcie zdania zmienia też kontekst pozostałych zdań.
5. **Problemy z Zadania 2 pozostają:** wszystkie cztery przykłady (id 3, 7, 9, 24) są nadal błędne. Przykłady 3, 7 i 9 mają tę samą błędną predykcję `amb`, a 24 zmienia się z `minus` na `amb`.

Wspólny wzorzec: zamrożony HerBERT lepiej niż TF-IDF ocenia znaczenie pojedynczych słów w kontekście, ale nie rozwiązuje problemu proporcji opinii, koncesji „niby… ale” i oceny różnych obiektów w jednej recenzji. Zamiast tego częściej i z dużą pewnością wybiera `amb`. Bilans w klasie `amb` wynosi zero, a w Macro-F1 mieści się w granicach niepewności oszacowania. Hipotezy i pomiary dla poszczególnych przykładów: [`results/experiment_log.md`](results/experiment_log.md).

Wynik na final test, wyłącznie dla finalnego systemu i dopiero po utworzeniu tagu `final-freeze`:

| System | Metryka główna | Metryki pomocnicze |
|---|---|---|
| [nazwa z `final_system.md`] | | |

## Finalny system (Zadanie 5)

Pełny zapis jest w `final_system.md`. [Krótkie uzasadnienie wyboru na podstawie validation.]

## Reprodukcja

* Python 3.12, biblioteki w wersjach z [`requirements.txt`](requirements.txt):

  ```bash
  python3.12 -m venv .venv
  .venv/bin/pip install -r requirements.txt
  ```
* Dane pobierają się automatycznie z Hugging Face (rewizja przypięta w `src/audit_and_split.py`).
* Kolejność uruchamiania:
  1. `.venv/bin/python src/audit_and_split.py`: audyt danych i zapis podziału w `splits/` (Zadanie 1);
  2. `.venv/bin/python src/baseline.py`: trivial baseline oraz TF-IDF + LogReg, wyniki w `results/validation/` (Zadanie 2);
  3. `.venv/bin/python src/pretrained.py`: zamrożony HerBERT + LogReg (mean pooling i ablacja `<s>`), wyniki w `results/validation/herbert_*` (Zadanie 3). Wymaga wcześniejszego kroku 2, bo porównuje się z zapisanymi predykcjami TF-IDF;
  4. `.venv/bin/python src/pretrained_examples.py`: pogłębiona analiza przykładów i kontrole założeń (pewność modeli, wkład n-gramów, test usuwania zdań, wielkie litery, `max_iter`, CPU vs MPS, długość tekstu, nakładanie się z KLEJ). Wynik tylko na ekranie, bo zawiera fragmenty recenzji. Wymaga kroków 2 i 3 (embeddingi z cache) i pobiera zbiory KLEJ z Hugging Face.
* Sprzęt: Apple Silicon (arm64), macOS. Zadanie 2 używa tylko CPU i trwa poniżej minuty, licząc z pobraniem danych.
* Zadanie 3: model `allegro/herbert-base-cased` pobiera się automatycznie z Hugging Face przy pierwszym uruchomieniu, z rewizji przypiętej w `src/pretrained.py`. Wag nie ma w repozytorium. Skrypt wybiera GPU MPS (Apple), CUDA albo CPU, w tej kolejności. Wyniki w README pochodzą z MPS na Apple M4 Pro. Embeddingi validation policzone na CPU różnią się od tych z MPS najwyżej o 7,6·10⁻⁶ i dają identyczne predykcje (0 różnic na 823). Na CUDA tego nie sprawdzałem. Embeddingi są zapisywane w `data/embeddings/` (poza repozytorium). Żeby zmierzyć czas ekstrakcji od nowa, usuń ten katalog.

## Ograniczenia

[Ograniczenia danych, protokołu i wyników. Czego wynik nie dowodzi.]

## Dziennik zmian

| Data | Zadanie | Co zmieniono i dlaczego |
|---|---|---|
| 2026-11-08 | 1 | Audyt danych, zapis oficjalnego podziału w `splits/`, uzupełnienie sekcji problemu, danych i protokołu. |
| 2026-11-08 | 1 | Przeniesienie skryptu audytu z `templates/` do `src/` (zgodnie z przeznaczeniem katalogów). Podział danych bez zmian. Tag `task-1` wskazuje commit `ae05713` sprzed przeniesienia. |
| 2026-11-29 | 2 | Dodanie `src/baseline.py` (trivial baseline i TF-IDF + LogReg, ewaluacja na validation z bootstrapowym CI), wyników w `results/validation/`, dziennika `results/experiment_log.md` oraz tabeli wyników i sekcji reprodukcji. Final test nieużywany. |
| 2026-12-16 | 3 | Dodanie `src/pretrained.py` (zamrożony HerBERT-base + LogReg, mean pooling i ablacja `<s>`, sparowany bootstrap różnicy vs TF-IDF), wyników `results/validation/herbert_*`, sekcji „Podejście pretrained” w README, wpisów w dzienniku eksperymentów oraz bibliotek w `requirements.txt`. W `src/baseline.py` funkcja `evaluate()` dostała opcjonalny argument `extra` (dodatkowe pola w JSON). Zachowanie i wyniki Zadania 2 bez zmian. Final test nieużywany. |
| 2026-12-16 | 3 | Dodanie `src/pretrained_examples.py` i rozbudowa analizy: pewność modeli, wkład n-gramów TF-IDF, test usuwania zdań, test wielkich liter, kontrole `max_iter` i CPU vs MPS, wynik wg długości tekstu, sprawdzenie nakładania się validation z benchmarkiem KLEJ (723 z 823 recenzji). Rozszerzone opisy miejsc, w których źródła lub pomiary nie dają odpowiedzi. Wyniki modeli bez zmian. Final test nieużywany. |

## Licencja projektu

[Na przykład MIT. Dane używane zgodnie z licencją opisaną w sekcji „Dane i licencja”.]