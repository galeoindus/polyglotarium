# देवनागरी — a complete reference

**The script of Hindi, Marathi, Nepali, Sanskrit and a dozen other languages, described from the letter up: 15 vowels, 33 consonants, 15 matras, 70 conjuncts, 10 signs and 10 numerals — with the rules that turn them into syllables, and the Unicode facts that decide whether two pieces of text are the same.**

Every table below is drawn from `packs/hi/script/devanagari.json`, the script inventory the Hindi pack carries. Change the data and the pack changes; this document is the human-readable view of the same file.

---

## 1. What kind of script this is

Devanagari (ISO 15924 code **Deva**) is an **abugida**, not an alphabet and not a syllabary.

- An alphabet spells every vowel with its own letter: `k` + `a`.
- A syllabary has one sign per syllable: one sign for `ka`, another for `ki`.
- An abugida writes the consonant with an **inherent vowel** built in, and marks any *other* vowel with a small attached sign.

In Devanagari the inherent vowel is **अ (a)**. So:

| You write | You read | Why |
|---|---|---|
| क | ka | the consonant carries अ |
| का | kā | ा replaces अ with आ |
| कि | ki | ि replaces अ with इ |
| क् | k | ् (virama) removes the vowel entirely |
| क्ष | kṣa | क् + ष, a conjunct, one syllable |

This one principle explains almost everything else in the script, including why Hindi spelling has more letters than sounds and why कमरा is *kamrā*, not *kamarā*.

**Direction:** left to right. **Unicode block:** U+0900–U+097F (Devanagari), U+1CD0–U+1CFF (Vedic extensions). **Languages:** Hindi (हिन्दी), Marathi (मराठी), Nepali (नेपाली), Sanskrit (संस्कृतम्), Konkani (कोंकणी), Bhojpuri (भोजपुरी), Maithili (मैथिली), Magahi (मगही), and more.

---

## 2. How one syllable is built

An **akshara** is one written syllable: an optional consonant cluster, exactly one vowel, and any nasal or breath marks.

```
कि   = क + ि            consonant + matra
क् + ष = क्ष             consonant + virama + consonant = cluster
हि + न् + दी = हिन्दी     2 aksharas, 4 letters, 2 syllables
```

Rules recorded in the script inventory:

1. A consonant starts an akshara unless the previous character was a virama — then it joins the cluster.
2. A matra attaches to the akshara it follows.
3. An independent vowel (अ, आ, इ …) starts its own akshara.
4. Anusvara, candrabindu and visarga attach to the akshara before them.
5. A virama-final consonant carries no vowel, so it does not add a syllable: हिन्दी has two.

---

## 3. Vowels — स्वर

Fifteen independent vowel letters. Each has a dependent form (**matra**) used after a consonant.

| अक्षर | IAST | नाम | लंबाई | स्थान | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|
| **अ** | a | अकार | short | central | अनार | pomegranate |
| **आ** | ā | आकार | long | central | आम | mango |
| **इ** | i | इकार | short | front | इमली | tamarind |
| **ई** | ī | ईकार | long | front | ईख | sugarcane |
| **उ** | u | उकार | short | back | उल्लू | owl |
| **ऊ** | ū | ऊकार | long | back | ऊन | wool |
| **ऋ** | r̥ | ऋकार | short | central | ऋषि | sage |
| **ॠ** | r̥̄ | ॠकार | long | central | ॠ | — |
| **ऌ** | ḷ | ऌकार | short | central | ऌ | — |
| **ए** | e | एकार | long | front | एक | one |
| **ऐ** | ai | ऐकार | long | front | ऐनक | spectacles |
| **ओ** | o | ओकार | long | back | ओस | dew |
| **औ** | au | औकार | long | back | औरत | woman |
| **ऍ** | ĕ | चंद्र ए | short | front | ऍ | — |
| **ऑ** | ŏ | चंद्र ओ | short | back | ऑफ़िस | office |

### 3.1 Matras — मात्राएँ

| मात्रा | IAST | नाम | क के साथ | टिप्पणी |
|---|---|---|---|---|
| **ा** | ā | आ की मात्रा | क का | follows the consonant |
| **ि** | i | इ की मात्रा | क कि | written before the consonant it follows phonetically |
| **ी** | ī | ई की मात्रा | क की | — |
| **ु** | u | उ की मात्रा | क कु | small hook below |
| **ू** | ū | ऊ की मात्रा | क कू | long hook below |
| **ृ** | r̥ | ऋ की मात्रा | क कृ | hook below, Sanskrit loans |
| **ॄ** | r̥̄ | ॠ की मात्रा | क कॄ | Sanskrit only |
| **ॢ** | ḷ | ऌ की मात्रा | क कॢ | Sanskrit only |
| **े** | e | ए की मात्रा | क के | one stroke above |
| **ै** | ai | ऐ की मात्रा | क कै | two strokes above |
| **ो** | o | ओ की मात्रा | क को | े plus ा |
| **ौ** | au | औ की मात्रा | क कौ | ै plus ा |
| **ॅ** | ĕ | चंद्र ए की मात्रा | क कॅ | loanwords |
| **ॉ** | ŏ | चंद्र ओ की मात्रा | क कॉ | loanwords |
| **्** | — | हलंत / विराम | क् | kills the inherent अ, joins consonants into a cluster |

Three of these are positional, not just decorative:

- **ि** is written *before* the consonant it follows phonetically: कि is `क` + `ि`, drawn as **कि**.
- **ो** and **ौ** are ligatures of े/ै with ा — that is why they look like two strokes.
- **्** is not a vowel at all; it is the *absence* of one.

### 3.2 Short and long

अ/आ, इ/ई, उ/ऊ differ only in length, and Hindi keeps the distinction in writing even where speech has merged it. ए and ओ are always long in Hindi, which is why there is no short e/o pair — the loanword letters ऍ (short e, as in *bed*) and ऑ (short o, as in *hot*) exist only for English borrowings.

---

## 4. Consonants — व्यंजन

33 consonants, arranged in the traditional order: five **vargas** of five, then four semivowels, then the sibilants and ह.

Each varga is one place of articulation, and inside it the five members follow the same pattern every time:

1. unvoiced · unaspirated — क
2. unvoiced · aspirated — ख
3. voiced · unaspirated — ग
4. voiced · aspirated — घ
5. nasal — ङ

That is the whole logic of the table. Once you know it, you can predict that ट has ठ, ड, ढ, ण beside it and that the aspirated member is always the second and fourth.

**क वर्ग**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **क** | ka | कंठ्य (velar) | स्पर्श (stop) | नहीं | नहीं | कमल | lotus |
| **ख** | kha | कंठ्य (velar) | स्पर्श (stop) | नहीं | हाँ | खरगोश | rabbit |
| **ग** | ga | कंठ्य (velar) | स्पर्श (stop) | हाँ | नहीं | गमला | flowerpot |
| **घ** | gha | कंठ्य (velar) | स्पर्श (stop) | हाँ | हाँ | घर | house |
| **ङ** | ṅa | कंठ्य (velar) | अनुनासिक (nasal) | हाँ | नहीं | वाङ्मय | literature |

**च वर्ग**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **च** | ca | तालव्य (palatal) | स्पर्श (stop) | नहीं | नहीं | चम्मच | spoon |
| **छ** | cha | तालव्य (palatal) | स्पर्श (stop) | नहीं | हाँ | छाता | umbrella |
| **ज** | ja | तालव्य (palatal) | स्पर्श (stop) | हाँ | नहीं | जहाज़ | ship |
| **झ** | jha | तालव्य (palatal) | स्पर्श (stop) | हाँ | हाँ | झरना | waterfall |
| **ञ** | ña | तालव्य (palatal) | अनुनासिक (nasal) | हाँ | नहीं | पञ्च | five (Sanskrit) |

**ट वर्ग**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **ट** | ṭa | मूर्धन्य (retroflex) | स्पर्श (stop) | नहीं | नहीं | टमाटर | tomato |
| **ठ** | ṭha | मूर्धन्य (retroflex) | स्पर्श (stop) | नहीं | हाँ | ठंडा | cold |
| **ड** | ḍa | मूर्धन्य (retroflex) | स्पर्श (stop) | हाँ | नहीं | डमरू | small drum |
| **ढ** | ḍha | मूर्धन्य (retroflex) | स्पर्श (stop) | हाँ | हाँ | ढक्कन | lid |
| **ण** | ṇa | मूर्धन्य (retroflex) | अनुनासिक (nasal) | हाँ | नहीं | कारण | reason |

**त वर्ग**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **त** | ta | दंत्य (dental) | स्पर्श (stop) | नहीं | नहीं | तराज़ू | weighing scale |
| **थ** | tha | दंत्य (dental) | स्पर्श (stop) | नहीं | हाँ | थैला | bag |
| **द** | da | दंत्य (dental) | स्पर्श (stop) | हाँ | नहीं | दवात | inkwell |
| **ध** | dha | दंत्य (dental) | स्पर्श (stop) | हाँ | हाँ | धनुष | bow |
| **न** | na | दंत्य (dental) | अनुनासिक (nasal) | हाँ | नहीं | नल | tap |

**प वर्ग**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **प** | pa | ओष्ठ्य (labial) | स्पर्श (stop) | नहीं | नहीं | पतंग | kite |
| **फ** | pha | ओष्ठ्य (labial) | स्पर्श (stop) | नहीं | हाँ | फल | fruit |
| **ब** | ba | ओष्ठ्य (labial) | स्पर्श (stop) | हाँ | नहीं | बकरी | goat |
| **भ** | bha | ओष्ठ्य (labial) | स्पर्श (stop) | हाँ | हाँ | भालू | bear |
| **म** | ma | ओष्ठ्य (labial) | अनुनासिक (nasal) | हाँ | नहीं | मछली | fish |

**अंत्यस्थ**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **य** | ya | तालव्य (palatal) | अंत्यस्थ (semivowel) | हाँ | नहीं | यज्ञ | sacrifice |
| **र** | ra | मूर्धन्य (retroflex) | अंत्यस्थ (semivowel) | हाँ | नहीं | रथ | chariot |
| **ल** | la | दंत्य (dental) | अंत्यस्थ (semivowel) | हाँ | नहीं | लड्डू | sweet |
| **व** | va | दंत्योष्ठ्य (labiodental) | अंत्यस्थ (semivowel) | हाँ | नहीं | वन | forest |

**ऊष्म**

| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |
|---|---|---|---|---|---|---|---|
| **श** | śa | तालव्य (palatal) | ऊष्म (fricative) | नहीं | नहीं | शेर | lion |
| **ष** | ṣa | मूर्धन्य (retroflex) | ऊष्म (fricative) | नहीं | नहीं | षट्कोण | hexagon |
| **स** | sa | दंत्य (dental) | ऊष्म (fricative) | नहीं | नहीं | सड़क | road |
| **ह** | ha | कंठ्य (velar) | ऊष्म (fricative) | हाँ | नहीं | हाथी | elephant |

**Aspiration is a real distinction, not a spelling habit.** काल (time) and खाल (skin) are different words; so are दाल (lentils) and धाल.

**Retroflex vs dental is also real.** ट/ठ/ड/ढ/ण are made with the tongue curled back; त/थ/द/ध/न with the tongue at the teeth. English speakers hear both as "t" and "d"; Hindi speakers do not.

### 4.1 Nukta letters — नुक़्ता

A dot (़, U+093C) under a letter borrows it for a sound Hindi took from Persian, Arabic and English.

| अक्षर | IAST | बना | उच्चारण | उदाहरण | अर्थ |
|---|---|---|---|---|---|
| **क़** | qa | क + ़ | voiceless uvular stop, Persian/Arabic loans | क़लम | pen |
| **ख़** | ḵẖa | ख + ़ | voiceless uvular fricative | ख़बर | news |
| **ग़** | ġa | ग + ़ | voiced uvular fricative | ग़ुबार | dust |
| **ज़** | za | ज + ़ | voiced alveolar fricative | ज़मीन | land |
| **ड़** | ṛa | ड + ़ | retroflex flap | बड़ा | big |
| **ढ़** | ṛha | ढ + ़ | retroflex aspirated flap | पढ़ना | to read |
| **फ़** | fa | फ + ़ | voiceless labiodental fricative | फ़ोन | phone |
| **य़** | ẏa | य + ़ | flapped y, Bengali loanwords | य़ | — |

Note what the dot does to ड and ढ: **ड़** and **ढ़** are flaps, not stops — बड़ा (*baṛā*, big) against बड़ा without the dot would be a different word entirely. These two are the most frequent nukta letters in everyday Hindi.

---

## 5. Signs — संकेत

| चिह्न | नाम | IAST | कार्य | उदाहरण |
|---|---|---|---|---|
| **ं** | अनुस्वार | ṃ | nasalises the preceding vowel; before a stop it assimilates to that stop's nasal (सं + कल्प → संकल्प) | हिंदी |
| **ँ** | चंद्रबिंदु | m̐ | nasalises the vowel; common in भोँपू? no — e.g. हँसी, आँख | आँख |
| **ः** | विसर्ग | ḥ | final voiceless h; Sanskrit loans, often silent in Hindi | दुःख |
| **्** | हलंत (virama) | — | removes the inherent अ and joins the consonant to the next | क् + ष = क्ष |
| **ऽ** | अवग्रह | ’ | marks an elided अ in Sanskrit, e.g. सोऽहम् | सोऽहम् |
| **ॐ** | प्रणव / ओम् | oṃ | sacred syllable, a ligature of अ+उ+ं | ॐ |
| **॰** | संक्षिप्ति चिह्न | — | abbreviation mark, e.g. डॉ॰ | डॉ॰ |
| **।** | पूर्ण विराम (danda) | | | full stop in Devanagari text | यह घर है। |
| **॥** | दोहरा दंड | || | ends a verse or a section | ॥ १ ॥ |
| **ॱ** | नुक़्ता (standalone) | — | combining dot used to derive loanword letters | ज़ |

### 5.1 The anusvara rule

ं marks nasalisation, and *which* nasal it stands for depends on the consonant that follows:

| Written | Sounds like | Example |
|---|---|---|
| सं + क | सङ्क | संकल्प |
| सं + च | सञ्च | संचय |
| सं + ट | सण्ट | कंटक |
| सं + त | सन्त | संत |
| सं + प | सम्प | संपर्क |

Before a semivowel or ह it is pronounced as nasalisation of the vowel, not as a separate consonant: संसार, सिंह.

### 5.2 The danda

। ends a sentence where English uses a full stop, and ॥ closes a verse. Modern Hindi also accepts the Latin full stop, and this project accepts both on input but writes ।

---

## 6. Conjuncts — संयुक्ताक्षर

Two or more consonants with no vowel between them. Written three ways:

1. **Virama:** क् + ष → क्ष (the components stay visible).
2. **Stacking:** the second consonant shrinks under the first — क् + त → क्त.
3. **Fused form:** the pair has a shape of its own — ज् + ञ → ज्ञ, त् + र → त्र.

The pack lists 70 of the ones that actually appear in Hindi text. Three of them are so common they behave like letters: **क्ष**, **त्र**, **ज्ञ**.

| संयुक्ताक्षर | घटक | IAST | उदाहरण | अर्थ |
|---|---|---|---|---|
| **क्ष** | क + ष | kṣa | क्षेत्र | field |
| **त्र** | त + र | tra | त्रिशूल | trident |
| **ज्ञ** | ज + ञ | jña | ज्ञान | knowledge |
| **श्र** | श + र | śra | श्रम | labour |
| **द्य** | द + य | dya | विद्या | learning |
| **द्व** | द + व | dva | द्वार | door |
| **द्ध** | द + ध | ddha | बुद्ध | the awakened one |
| **द्भ** | द + भ | dbha | अद्भुत | wonderful |
| **द्म** | द + म | dma | पद्म | lotus |
| **द्र** | द + र | dra | द्रव्य | substance |
| **न्द** | न + द | nda | आनंद | joy |
| **न्द्र** | न + द + र | ndra | चंद्र | moon |
| **न्त** | न + त | nta | संत | saint |
| **न्त्र** | न + त + र | ntra | यंत्र | machine |
| **म्प** | म + प | mpa | संपर्क | contact |
| **म्ब** | म + ब | mba | अंबर | sky |
| **म्भ** | म + भ | mbha | अंभ | water |
| **ल्ल** | ल + ल | lla | फ़िल्ली? → बल्ला | bat |
| **ल्प** | ल + प | lpa | अल्प | little |
| **ल्य** | ल + य | lya | मूल्य | value |
| **ष्ट** | ष + ट | ṣṭa | कष्ट | trouble |
| **ष्ठ** | ष + ठ | ṣṭha | श्रेष्ठ | best |
| **ष्ण** | ष + ण | ṣṇa | कृष्ण | Krishna |
| **स्ट** | स + ट | sṭa | स्टेशन | station |
| **स्त** | स + त | sta | स्त्री | woman |
| **स्त्र** | स + त + र | stra | अस्त्र | weapon |
| **स्थ** | स + थ | stha | स्थान | place |
| **स्न** | स + न | sna | स्नान | bath |
| **स्प** | स + प | spa | स्पर्श | touch |
| **स्म** | स + म | sma | स्मरण | remembrance |
| **स्व** | स + व | sva | स्वर | note, vowel |
| **क्र** | क + र | kra | क्रम | order |
| **क्त** | क + त | kta | भक्त | devotee |
| **क्य** | क + य | kya | क्यों? → साक्य | — |
| **ग्य** | ग + य | gya | भाग्य | fate |
| **घ्न** | घ + न | ghna | विघ्न | obstacle |
| **च्छ** | च + छ | ccha | इच्छा | wish |
| **ञ्ज** | ञ + ज | ñja | मंजू? → अंजलि | — |
| **ण्ड** | ण + ड | ṇḍa | मंडल? → अंडा | — |
| **ण्य** | ण + य | ṇya | पुण्य | virtue |
| **त्त** | त + त | tta | उत्तम | excellent |
| **त्र्य** | त + र + य | trya | पत्र्य? → पात्र्य | — |
| **थ्य** | थ + य | thya | स्वास्थ्य | health |
| **द्ध** | द + ध | ddha | सिद्ध | proven |
| **न्य** | न + य | nya | धन्य | grateful |
| **न्न** | न + न | nna | अन्न | grain |
| **ब्ध** | ब + ध | bdha | लब्ध | obtained |
| **ब्य** | ब + य | bya | अब्य? → लाब्य | — |
| **म्न** | म + न | mna | निम्न | low |
| **म्य** | म + य | mya | गम्य | accessible |
| **र्य** | र + य | rya | कार्य | work |
| **र्व** | र + व | rva | पर्व | festival |
| **र्ष** | र + ष | rṣa | हर्ष | joy |
| **र्श** | र + श | rśa | दर्शन | sight |
| **र्ह** | र + ह | rha | गर्ह? → अर्ह | — |
| **ह्म** | ह + म | hma | ब्रह्म | Brahman |
| **ह्न** | ह + न | hna | चिह्न | mark |
| **ह्य** | ह + य | hya | सह्य | tolerable |
| **ट्र** | ट + र | ṭra | ट्रेन | train |
| **ड्र** | ड + र | ḍra | ड्राइवर | driver |
| **फ्र** | फ + र | phra | फ्रॉक | frock |
| **प्र** | प + र | pra | प्रेम | love |
| **ब्र** | ब + र | bra | ब्रह्म | Brahman |
| **भ्र** | भ + र | bhra | भ्रम | illusion |
| **म्र** | म + र | mra | नम्र | humble |
| **व्य** | व + य | vya | व्यक्ति | person |
| **व्र** | व + र | vra | व्रत | vow |
| **श्य** | श + य | śya | अश्य? → कश्यप | — |
| **श्व** | श + व | śva | अश्व | horse |
| **स्व** | स + व | sva | स्वाद | taste |

### 6.1 Reading a long cluster

```
क्षेत्र   क् + ष + े + त् + र      kṣetra   field
स्त्री    स् + त् + र + ी          strī     woman
कार्य    का + र् + य              kārya    work
```

The vowel goes on the *last* consonant of the cluster; everything before it is consonant + virama.

---

## 7. Numerals — अंक

| देवनागरी | मान | नाम | IAST | अंग्रेज़ी |
|---|---|---|---|---|
| **०** | 0 | शून्य | śūnya | zero |
| **१** | 1 | एक | ek | one |
| **२** | 2 | दो | do | two |
| **३** | 3 | तीन | tīn | three |
| **४** | 4 | चार | cār | four |
| **५** | 5 | पाँच | pāñc | five |
| **६** | 6 | छह | chah | six |
| **७** | 7 | सात | sāt | seven |
| **८** | 8 | आठ | āṭh | eight |
| **९** | 9 | नौ | nau | nine |

Devanagari digits are used in Hindi, Marathi and Nepali print, but Latin digits are equally common and both are read identically. Both are recorded in the pack's numerals module; conversion is left to whichever tool consumes the data.

---

## 8. Punctuation — विराम चिह्न

| चिह्न | नाम | देवनागरी रूप | लैटिन रूप | प्रयोग |
|---|---|---|---|---|
| । | पूर्ण विराम | । | . | sentence end |
| ॥ | दोहरा दंड | ॥ | || | verse end |
| , | अल्प विराम | , | , | comma |
| ? | प्रश्न चिह्न | ? | ? | question |
| ! | विस्मयादिबोधक | ! | ! | exclamation |
| - | योजक | - | - | hyphen |
| ‘ ’ | एकल उद्धरण | ‘ ’ | ' ' | single quotes |
| “ ” | दोहरा उद्धरण | “ ” | " " | double quotes |
| ( | कोष्ठक आरंभ | ( | ( | open bracket |
| ) | कोष्ठक अंत | ) | ) | close bracket |

---

## 9. Schwa deletion — the rule that changes the pronunciation

Hindi writes the inherent अ but often does not say it. The pattern:

| Written | Read | Not |
|---|---|---|
| कमरा | kamrā | kamarā |
| किताब | kitāb | kitāba |
| लड़का | laṛkā | laṛakā |
| नमस्ते | namaste | namaste (final e is written) |

Two romanisation rules recorded in the pack:

1. **A word-final inherent अ is dropped:** किताब → kitāb, कमरा → kamarā (the final letter there is आ, so it stays).
2. **A word-final conjunct keeps it:** क्षेत्र → kṣetra, कृष्ण → kṛṣṇa, मंत्र → mantra. Sanskrit loans keep the final vowel.

Medial schwa deletion (कमरा → kam-rā, not ka-ma-rā) is *not* implemented: it needs a syllabification model, and guessing it wrong is worse than leaving it. This is stated as a limit rather than hidden.

---

## 10. Transliteration schemes

Three schemes matter, and they disagree in small, consequential ways.

| अक्षर | IAST | ISO 15919 | ITRANS |
|---|---|---|---|
| अ | a | a | a |
| आ | ā | ā | A |
| इ | i | i | i |
| ई | ī | ī | I |
| उ | u | u | u |
| ऊ | ū | ū | U |
| ऋ | r̥ | r̥ | RRi |
| ए | e | e | e |
| ऐ | ai | ai | ai |
| ओ | o | o | o |
| औ | au | au | au |
| क | ka | ka | k |
| ख | kha | kha | kh |
| ग | ga | ga | g |
| घ | gha | gha | gh |
| च | ca | ca | ch |
| ज | ja | ja | j |
| ट | ṭa | ṭa | T |
| त | ta | ta | t |
| द | da | da | d |
| न | na | na | n |
| प | pa | pa | p |
| ब | ba | ba | b |
| म | ma | ma | m |
| य | ya | ya | y |
| र | ra | ra | r |
| ल | la | la | l |
| व | va | va | v |
| श | śa | śa | sh |
| ष | ṣa | ṣa | Sh |
| स | sa | sa | s |
| ह | ha | ha | h |
| ड़ | ṛa | r̥a | R |

- **IAST** (International Alphabet of Sanskrit Transliteration) is the scholarly default, with diacritics: ā ī ū ṛ ṣ ṭ ḍ ṇ ś ṃ ḥ.
- **ISO 15919** is the international standard. It differs from IAST in a few vowels; here ऋ is written **r̥** so that it cannot be confused with ड़ (**ṛ**).
- **ITRANS** is ASCII, made for typing: `A` for आ, `T` for ट, `Sh` for ष, `~N` for ङ.

Case matters in ITRANS: `k` is क, `K` is ख़, `T` is ट, `t` is त, `sh` is श, `Sh` is ष. Typing `mAn` gives मान; typing `man` gives मन.

---

## 11. Unicode: the details that break text matching

1. **Composition exclusions.** क़ exists as U+0958, but Unicode forbids composing it, so NFC *decomposes* it into क + ़ (U+0915 U+093C). Two strings that look identical may be different byte sequences. `normalize()` applies NFC, which settles it.
2. **Zero-width joiner and non-joiner** (U+200D, U+200C) appear in real text and change rendering, not meaning. Both are recorded as normalization notes in the pack.
3. **Virama + ZWJ** is how a half-form is forced (क्‍ष); after normalisation it is just क्ष.
4. **Combining marks have no width**; counting characters is not counting letters. Use akshara analysis, not `len()`.

```python
from polyglot.script import normalize, aksharas, syllable_count, Inventory
inv = Inventory.load("packs/hi/script/devanagari.json")
normalize("\u0958")            # 'क़' as base + nukta
[len(str(a)) for a in aksharas("हिन्दी", inv)]
syllable_count("हिन्दी", inv)    # 2
```

---

## 12. Common mistakes

| Mistake | Correct | Why |
|---|---|---|
| Writing कि as क + ि in the wrong order | कि | the matra is drawn before, encoded after |
| Forgetting the virama in a cluster | क्ष not कष | कष is ka-ṣa, two syllables |
| Using फ for English *f* | फ़ | फ is aspirated p; फ़ is f |
| Dropping the nukta in ज़रूरत | ज़रूरत | ज़ is z, ज is j |
| Assuming सं + त = सन्त is wrong | it is right | anusvara assimilates to the following stop |
| Reading every written अ aloud | कमरा = kamrā | final schwa is silent |
| Sorting Devanagari by code point | sort by akshara | matras sort before consonants |

---

## 13. How this project stores the script

`packs/hi/script/devanagari.json` holds the inventory as data:

```json
{
  "schema": "polyglot.script/1",
  "script": "Devanagari",
  "type": "abugida",
  "inherent_vowel": "अ (a)",
  "counts": {"independent_vowels": 15, "consonants": 33, "matras": 15,
             "conjuncts": 70, "signs": 10, "numerals": 10},
  "vowels": [{"char": "अ", "iast": "a", "name": "अकार", "example": "अनार"}],
  "consonants": [{"char": "क", "iast": "ka", "place": "कंठ्य (velar)",
                  "voiced": false, "aspirated": false, "example": "कमल"}]
}
```

The code never hard-codes a letter: it reads this file, so a second Devanagari language (Marathi, Nepali, Sanskrit) can reuse the inventory and change only its lexicon and grammar.

---

*Generated from the pack by `tools/build_devanagari_doc.py`. Facts about Unicode follow the Unicode Standard, chapter 12 (South and Central Asia); the letter order and varga structure follow the traditional Sanskrit varnamala as used in Hindi pedagogy.*
