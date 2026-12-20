# The complete bilingual set

**Every layer of the Hindi pack in one document: the script letter by letter, the words in both directions, the names, the idioms with their literal meaning and their अनर्थ, the traps, and the grammar tables.**

Generated from the pack by `tools/build_full_set_doc.py`. If a row here is wrong, the fix belongs in the JSON, not in this file.

## Contents

| Part | Layer | Rows |
|---|---|---|
| 1 | Script — vowels, matras, consonants, nukta, signs, conjuncts, numerals, punctuation | 171 |
| 2 | Words, English → Hindi | 608 |
| 3 | Words, Hindi → English | 688 |
| 4 | Names | 161 |
| 5 | Phrases | 35 |
| 6 | Idioms — शब्दार्थ, अर्थ, English, अनर्थ | 80 |
| 7 | Meanings — polysemy 40, kinship 17, traps 18 | 75 |
| 8 | Grammar — pronouns 12, prepositions 33 | 45 |

---

## Part 1 · Script

### 1.1 Vowels — स्वर

| अक्षर | IAST | नाम | English name | Place | Example | Meaning |
|---|---|---|---|---|---|---|
| **अ** | a | अकार | a — short central vowel | central, short | अनार | pomegranate |
| **आ** | ā | आकार | ā — long central vowel | central, long | आम | mango |
| **इ** | i | इकार | i — short front vowel | front, short | इमली | tamarind |
| **ई** | ī | ईकार | ī — long front vowel | front, long | ईख | sugarcane |
| **उ** | u | उकार | u — short back vowel | back, short | उल्लू | owl |
| **ऊ** | ū | ऊकार | ū — long back vowel | back, long | ऊन | wool |
| **ऋ** | r̥ | ऋकार | r̥ — short central vowel | central, short | ऋषि | sage |
| **ॠ** | r̥̄ | ॠकार | r̥̄ — long central vowel | central, long | ॠ | — |
| **ऌ** | ḷ | ऌकार | ḷ — short central vowel | central, short | ऌ | — |
| **ए** | e | एकार | e — long front vowel | front, long | एक | one |
| **ऐ** | ai | ऐकार | ai — long front vowel | front, long | ऐनक | spectacles |
| **ओ** | o | ओकार | o — long back vowel | back, long | ओस | dew |
| **औ** | au | औकार | au — long back vowel | back, long | औरत | woman |
| **ऍ** | ĕ | चंद्र ए | ĕ — short front vowel | front, short | ऍ | — |
| **ऑ** | ŏ | चंद्र ओ | ŏ — short back vowel | back, short | ऑफ़िस | office |

### 1.2 Matras — मात्राएँ

| मात्रा | IAST | नाम | English name | क के साथ |
|---|---|---|---|---|
| **ा** | ā | आ की मात्रा | ā-matra | क का |
| **ि** | i | इ की मात्रा | i-matra | क कि |
| **ी** | ī | ई की मात्रा | ī-matra | क की |
| **ु** | u | उ की मात्रा | u-matra | क कु |
| **ू** | ū | ऊ की मात्रा | ū-matra | क कू |
| **ृ** | r̥ | ऋ की मात्रा | r̥-matra | क कृ |
| **ॄ** | r̥̄ | ॠ की मात्रा | r̥̄-matra | क कॄ |
| **ॢ** | ḷ | ऌ की मात्रा | ḷ-matra | क कॢ |
| **े** | e | ए की मात्रा | e-matra | क के |
| **ै** | ai | ऐ की मात्रा | ai-matra | क कै |
| **ो** | o | ओ की मात्रा | o-matra | क को |
| **ौ** | au | औ की मात्रा | au-matra | क कौ |
| **ॅ** | ĕ | चंद्र ए की मात्रा | ĕ-matra | क कॅ |
| **ॉ** | ŏ | चंद्र ओ की मात्रा | ŏ-matra | क कॉ |
| **्** | — | हलंत / विराम | virama (vowel killer) | क् |

### 1.3 Consonants — व्यंजन

| अक्षर | IAST | स्थान (place) | प्रकार (manner) | घोष | महाप्राण | Example | Meaning |
|---|---|---|---|---|---|---|---|
| **क** | ka | कंठ्य (velar) | स्पर्श (stop) | unvoiced | plain | कमल | lotus |
| **ख** | kha | कंठ्य (velar) | स्पर्श (stop) | unvoiced | aspirated | खरगोश | rabbit |
| **ग** | ga | कंठ्य (velar) | स्पर्श (stop) | voiced | plain | गमला | flowerpot |
| **घ** | gha | कंठ्य (velar) | स्पर्श (stop) | voiced | aspirated | घर | house |
| **ङ** | ṅa | कंठ्य (velar) | अनुनासिक (nasal) | voiced | plain | वाङ्मय | literature |
| **च** | ca | तालव्य (palatal) | स्पर्श (stop) | unvoiced | plain | चम्मच | spoon |
| **छ** | cha | तालव्य (palatal) | स्पर्श (stop) | unvoiced | aspirated | छाता | umbrella |
| **ज** | ja | तालव्य (palatal) | स्पर्श (stop) | voiced | plain | जहाज़ | ship |
| **झ** | jha | तालव्य (palatal) | स्पर्श (stop) | voiced | aspirated | झरना | waterfall |
| **ञ** | ña | तालव्य (palatal) | अनुनासिक (nasal) | voiced | plain | पञ्च | five (Sanskrit) |
| **ट** | ṭa | मूर्धन्य (retroflex) | स्पर्श (stop) | unvoiced | plain | टमाटर | tomato |
| **ठ** | ṭha | मूर्धन्य (retroflex) | स्पर्श (stop) | unvoiced | aspirated | ठंडा | cold |
| **ड** | ḍa | मूर्धन्य (retroflex) | स्पर्श (stop) | voiced | plain | डमरू | small drum |
| **ढ** | ḍha | मूर्धन्य (retroflex) | स्पर्श (stop) | voiced | aspirated | ढक्कन | lid |
| **ण** | ṇa | मूर्धन्य (retroflex) | अनुनासिक (nasal) | voiced | plain | कारण | reason |
| **त** | ta | दंत्य (dental) | स्पर्श (stop) | unvoiced | plain | तराज़ू | weighing scale |
| **थ** | tha | दंत्य (dental) | स्पर्श (stop) | unvoiced | aspirated | थैला | bag |
| **द** | da | दंत्य (dental) | स्पर्श (stop) | voiced | plain | दवात | inkwell |
| **ध** | dha | दंत्य (dental) | स्पर्श (stop) | voiced | aspirated | धनुष | bow |
| **न** | na | दंत्य (dental) | अनुनासिक (nasal) | voiced | plain | नल | tap |
| **प** | pa | ओष्ठ्य (labial) | स्पर्श (stop) | unvoiced | plain | पतंग | kite |
| **फ** | pha | ओष्ठ्य (labial) | स्पर्श (stop) | unvoiced | aspirated | फल | fruit |
| **ब** | ba | ओष्ठ्य (labial) | स्पर्श (stop) | voiced | plain | बकरी | goat |
| **भ** | bha | ओष्ठ्य (labial) | स्पर्श (stop) | voiced | aspirated | भालू | bear |
| **म** | ma | ओष्ठ्य (labial) | अनुनासिक (nasal) | voiced | plain | मछली | fish |
| **य** | ya | तालव्य (palatal) | अंत्यस्थ (semivowel) | voiced | plain | यज्ञ | sacrifice |
| **र** | ra | मूर्धन्य (retroflex) | अंत्यस्थ (semivowel) | voiced | plain | रथ | chariot |
| **ल** | la | दंत्य (dental) | अंत्यस्थ (semivowel) | voiced | plain | लड्डू | sweet |
| **व** | va | दंत्योष्ठ्य (labiodental) | अंत्यस्थ (semivowel) | voiced | plain | वन | forest |
| **श** | śa | तालव्य (palatal) | ऊष्म (fricative) | unvoiced | plain | शेर | lion |
| **ष** | ṣa | मूर्धन्य (retroflex) | ऊष्म (fricative) | unvoiced | plain | षट्कोण | hexagon |
| **स** | sa | दंत्य (dental) | ऊष्म (fricative) | unvoiced | plain | सड़क | road |
| **ह** | ha | कंठ्य (velar) | ऊष्म (fricative) | voiced | plain | हाथी | elephant |

### 1.4 Nukta letters

| अक्षर | IAST | बना | Example | Meaning |
|---|---|---|---|---|
| **क़** | qa | क + ़ | क़लम | pen |
| **ख़** | ḵẖa | ख + ़ | ख़बर | news |
| **ग़** | ġa | ग + ़ | ग़ुबार | dust |
| **ज़** | za | ज + ़ | ज़मीन | land |
| **ड़** | ṛa | ड + ़ | बड़ा | big |
| **ढ़** | ṛha | ढ + ़ | पढ़ना | to read |
| **फ़** | fa | फ + ़ | फ़ोन | phone |
| **य़** | ẏa | य + ़ | य़ | — |

### 1.5 Signs — संकेत

| चिह्न | नाम | English | IAST | कार्य |
|---|---|---|---|---|
| **ं** | अनुस्वार | anusvara | ṃ | nasalises the preceding vowel; before a stop it assimilates to that stop's nasal (सं + कल्प → संकल्प) |
| **ँ** | चंद्रबिंदु | candrabindu | m̐ | nasalises the vowel; common in भोँपू? no — e.g. हँसी, आँख |
| **ः** | विसर्ग | visarga | ḥ | final voiceless h; Sanskrit loans, often silent in Hindi |
| **्** | हलंत (virama) | virama | — | removes the inherent अ and joins the consonant to the next |
| **ऽ** | अवग्रह | avagraha | ’ | marks an elided अ in Sanskrit, e.g. सोऽहम् |
| **ॐ** | प्रणव / ओम् | om | oṃ | sacred syllable, a ligature of अ+उ+ं |
| **॰** | संक्षिप्ति चिह्न | abbreviation mark | — | abbreviation mark, e.g. डॉ॰ |
| **।** | पूर्ण विराम (danda) | danda | | | full stop in Devanagari text |
| **॥** | दोहरा दंड | double danda | || | ends a verse or a section |
| **ॱ** | नुक़्ता (standalone) | nukta | — | combining dot used to derive loanword letters |

### 1.6 Conjuncts — संयुक्ताक्षर

| संयुक्ताक्षर | घटक | IAST | Example | Meaning |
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

### 1.7 Numerals — अंक

| देवनागरी | Value | नाम | IAST | English |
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

### 1.8 Punctuation — विराम चिह्न

| चिह्न | नाम | English | Use |
|---|---|---|---|
| । | पूर्ण विराम | full stop | sentence end |
| ॥ | दोहरा दंड | double danda | verse end |
| , | अल्प विराम | comma | comma |
| ? | प्रश्न चिह्न | question mark | question |
| ! | विस्मयादिबोधक | exclamation mark | exclamation |
| - | योजक | hyphen | hyphen |
| ‘ ’ | एकल उद्धरण | single quotes | single quotes |
| “ ” | दोहरा उद्धरण | double quotes | double quotes |
| ( | कोष्ठक आरंभ | open bracket | open bracket |
| ) | कोष्ठक अंत | close bracket | close bracket |

---

## Part 2 · Words, English → Hindi

| English | Hindi | Roman | Part of speech | Gender | Plural |
|---|---|---|---|---|---|
| English | **अंग्रेज़ी** |  | adj |  |  |
| Hindi | **हिन्दी** |  | adj |  |  |
| Indian | **भारतीय** |  | adj |  |  |
| afraid | **डरा** |  | adj |  |  |
| angry | **नाराज़** |  | adj |  |  |
| bad | **बुरा** |  | adj |  |  |
| beautiful | **सुंदर** |  | adj |  |  |
| big | **बड़ा** |  | adj |  |  |
| bitter | **कड़वा** |  | adj |  |  |
| black | **काला** |  | adj |  |  |
| blue | **नीला** |  | adj |  |  |
| brave | **बहादुर** |  | adj |  |  |
| bright | **चमकीला** |  | adj |  |  |
| brown | **भूरा** |  | adj |  |  |
| busy | **व्यस्त** |  | adj |  |  |
| careful | **सावधान** |  | adj |  |  |
| clean | **साफ़** |  | adj |  |  |
| clever | **चतुर** |  | adj |  |  |
| cold | **ठंडा** |  | adj |  |  |
| dangerous | **ख़तरनाक** |  | adj |  |  |
| deep | **गहरा** |  | adj |  |  |
| different | **अलग** |  | adj |  |  |
| difficult | **मुश्किल** |  | adj |  |  |
| dirty | **गंदा** |  | adj |  |  |
| dry | **सूखा** |  | adj |  |  |
| easy | **आसान** |  | adj |  |  |
| empty | **ख़ाली** |  | adj |  |  |
| famous | **प्रसिद्ध** |  | adj |  |  |
| far | **दूर** |  | adj |  |  |
| fast | **तेज़** |  | adj |  |  |
| fat | **मोटा** |  | adj |  |  |
| few | **कुछ** |  | adj |  |  |
| fine | **ठीक** |  | adj |  |  |
| first | **पहला** |  | adj |  |  |
| free | **आज़ाद** |  | adj |  |  |
| fresh | **ताज़ा** |  | adj |  |  |
| full | **भरा** |  | adj |  |  |
| glad | **प्रसन्न** |  | adj |  |  |
| good | **अच्छा** |  | adj |  |  |
| green | **हरा** |  | adj |  |  |
| grey | **स्लेटी** |  | adj |  |  |
| half | **आधा** |  | adj |  |  |
| happy | **ख़ुश** |  | adj |  |  |
| hard | **कठिन** |  | adj |  |  |
| healthy | **स्वस्थ** |  | adj |  |  |
| heavy | **भारी** |  | adj |  |  |
| high | **ऊँचा** |  | adj |  |  |
| honest | **ईमानदार** |  | adj |  |  |
| hot | **गरम** |  | adj |  |  |
| hungry | **भूखा** |  | adj |  |  |
| important | **ज़रूरी** |  | adj |  |  |
| impossible | **असंभव** |  | adj |  |  |
| kind | **दयालु** |  | adj |  |  |
| last | **आख़िरी** |  | adj |  |  |
| lazy | **आलसी** |  | adj |  |  |
| light | **हल्का** |  | adj |  |  |
| little | **थोड़ा** |  | adj |  |  |
| long | **लंबा** |  | adj |  |  |
| low | **नीचा** |  | adj |  |  |
| main | **मुख्य** |  | adj |  |  |
| many | **बहुत** |  | adj |  |  |
| near | **पास** |  | adj |  |  |
| new | **नया** |  | adj |  |  |
| next | **अगला** |  | adj |  |  |
| old | **पुराना** |  | adj |  |  |
| open | **खुला** |  | adj |  |  |
| orange | **नारंगी** |  | adj |  |  |
| other | **अन्य** |  | adj |  |  |
| own | **अपना** |  | adj |  |  |
| pink | **गुलाबी** |  | adj |  |  |
| poor | **ग़रीब** |  | adj |  |  |
| popular | **लोकप्रिय** |  | adj |  |  |
| possible | **संभव** |  | adj |  |  |
| proud | **गर्वित** |  | adj |  |  |
| purple | **बैंगनी** |  | adj |  |  |
| quick | **तेज़** |  | adj |  |  |
| quiet | **शांत** |  | adj |  |  |
| ready | **तैयार** |  | adj |  |  |
| real | **असली** |  | adj |  |  |
| red | **लाल** |  | adj |  |  |
| rich | **अमीर** |  | adj |  |  |
| right | **सही** |  | adj |  |  |
| sad | **दुखी** |  | adj |  |  |
| safe | **सुरक्षित** |  | adj |  |  |
| short | **छोटा** |  | adj |  |  |
| sick | **बीमार** |  | adj |  |  |
| simple | **सादा** |  | adj |  |  |
| slow | **धीमा** |  | adj |  |  |
| small | **छोटा** |  | adj |  |  |
| soft | **नरम** |  | adj |  |  |
| sour | **खट्टा** |  | adj |  |  |
| spicy | **तीखा** |  | adj |  |  |
| strong | **मज़बूत** |  | adj |  |  |
| sure | **निश्चित** |  | adj |  |  |
| sweet | **मीठा** |  | adj |  |  |
| tall | **लंबा** |  | adj |  |  |
| thin | **पतला** |  | adj |  |  |
| thirsty | **प्यासा** |  | adj |  |  |
| tired | **थका** |  | adj |  |  |
| true | **सच्चा** |  | adj |  |  |
| ugly | **बदसूरत** |  | adj |  |  |
| weak | **कमज़ोर** |  | adj |  |  |
| wet | **गीला** |  | adj |  |  |
| white | **सफ़ेद** |  | adj |  |  |
| whole | **पूरा** |  | adj |  |  |
| wrong | **ग़लत** |  | adj |  |  |
| yellow | **पीला** |  | adj |  |  |
| young | **जवान** |  | adj |  |  |
| again | **फिर** |  | adv |  |  |
| almost | **लगभग** |  | adv |  |  |
| alone | **अकेले** |  | adv |  |  |
| already | **पहले ही** |  | adv |  |  |
| also | **भी** |  | adv |  |  |
| always | **हमेशा** |  | adv |  |  |
| down | **नीचे** |  | adv |  |  |
| early | **जल्दी** |  | adv |  |  |
| enough | **काफ़ी** |  | adv |  |  |
| here | **यहाँ** |  | adv |  |  |
| inside | **अंदर** |  | adv |  |  |
| late | **देर** |  | adv |  |  |
| later | **बाद में** |  | adv |  |  |
| less | **कम** |  | adv |  |  |
| maybe | **शायद** |  | adv |  |  |
| more | **ज़्यादा** |  | adv |  |  |
| much | **बहुत** |  | adv |  |  |
| never | **कभी नहीं** |  | adv |  |  |
| now | **अब** |  | adv |  |  |
| often | **अक्सर** |  | adv |  |  |
| only | **सिर्फ़** |  | adv |  |  |
| outside | **बाहर** |  | adv |  |  |
| please | **कृपया** |  | adv |  |  |
| quickly | **जल्दी** |  | adv |  |  |
| quite | **काफ़ी** |  | adv |  |  |
| really | **सचमुच** |  | adv |  |  |
| slowly | **धीरे** |  | adv |  |  |
| sometimes | **कभी-कभी** |  | adv |  |  |
| soon | **जल्द** |  | adv |  |  |
| then | **तब** |  | adv |  |  |
| there | **वहाँ** |  | adv |  |  |
| today | **आज** |  | adv |  |  |
| together | **साथ** |  | adv |  |  |
| tomorrow | **कल** |  | adv |  |  |
| up | **ऊपर** |  | adv |  |  |
| very | **बहुत** |  | adv |  |  |
| well | **अच्छी तरह** |  | adv |  |  |
| yes | **हाँ** |  | adv |  |  |
| yesterday | **कल** |  | adv |  |  |
| although | **हालाँकि** |  | conj |  |  |
| and | **और** |  | conj |  |  |
| because | **क्योंकि** |  | conj |  |  |
| but | **लेकिन** |  | conj |  |  |
| if | **अगर** |  | conj |  |  |
| or | **या** |  | conj |  |  |
| so | **इसलिए** |  | conj |  |  |
| while | **जबकि** |  | conj |  |  |
| afternoon | **दोपहर** |  | noun | f | दोपहरें |
| age | **उम्र** |  | noun | f | उम्रें |
| air | **हवा** |  | noun | f | हवा |
| airport | **हवाई अड्डा** |  | noun | m | हवाई अड्डे |
| animal | **जानवर** |  | noun | m | जानवर |
| answer | **जवाब** |  | noun | m | जवाब |
| apple | **सेब** |  | noun | m | सेब |
| art | **कला** |  | noun | f | कलाएँ |
| baby | **शिशु** |  | noun | m | शिशु |
| bag | **थैला** |  | noun | m | थैले |
| banana | **केला** |  | noun | m | केले |
| bank | **बैंक** |  | noun | m | बैंक |
| bed | **बिस्तर** |  | noun | m | बिस्तर |
| beginning | **शुरुआत** |  | noun | f | शुरुआतें |
| bicycle | **साइकिल** |  | noun | f | साइकिलें |
| bird | **पक्षी** |  | noun | m | पक्षी |
| birthday | **जन्मदिन** |  | noun | m | जन्मदिन |
| blood | **खून** |  | noun | m | खून |
| boat | **नाव** |  | noun | f | नावें |
| body | **शरीर** |  | noun | m | शरीर |
| book | **किताब** |  | noun | f | किताबें |
| bottle | **बोतल** |  | noun | f | बोतलें |
| box | **डिब्बा** |  | noun | m | डिब्बे |
| boy | **लड़का** |  | noun | m | लड़के |
| bread | **रोटी** |  | noun | f | रोटियाँ |
| breakfast | **नाश्ता** |  | noun | m | नाश्ते |
| bridge | **पुल** |  | noun | m | पुल |
| brother | **भाई** |  | noun | m | भाई |
| bus | **बस** |  | noun | f | बसें |
| business | **व्यापार** |  | noun | m | व्यापार |
| butter | **मक्खन** |  | noun | m | मक्खन |
| car | **कार** |  | noun | f | कारें |
| cat | **बिल्ली** |  | noun | f | बिल्लियाँ |
| chair | **कुर्सी** |  | noun | f | कुर्सियाँ |
| chance | **मौक़ा** |  | noun | m | मौक़े |
| child | **बच्चा** |  | noun | m | बच्चे |
| city | **शहर** |  | noun | m | शहर |
| class | **कक्षा** |  | noun | f | कक्षाएँ |
| clerk | **लिपिक** |  | noun | m | लिपिक |
| cloth | **कपड़ा** |  | noun | m | कपड़े |
| cloud | **बादल** |  | noun | m | बादल |
| coffee | **कॉफ़ी** |  | noun | f | कॉफ़ी |
| coin | **सिक्का** |  | noun | m | सिक्के |
| college | **कॉलेज** |  | noun | m | कॉलेज |
| colour | **रंग** |  | noun | m | रंग |
| company | **कंपनी** |  | noun | f | कंपनियाँ |
| computer | **कंप्यूटर** |  | noun | m | कंप्यूटर |
| cook | **रसोइया** |  | noun | m | रसोइये |
| country | **देश** |  | noun | m | देश |
| cow | **गाय** |  | noun | f | गायें |
| culture | **संस्कृति** |  | noun | f | संस्कृतियाँ |
| cup | **प्याला** |  | noun | m | प्याले |
| darkness | **अंधेरा** |  | noun | m | अंधेरा |
| daughter | **बेटी** |  | noun | f | बेटियाँ |
| day | **दिन** |  | noun | m | दिन |
| death | **मृत्यु** |  | noun | f | मृत्यु |
| doctor | **डॉक्टर** |  | noun | m | डॉक्टर |
| dog | **कुत्ता** |  | noun | m | कुत्ते |
| door | **दरवाज़ा** |  | noun | m | दरवाज़े |
| dream | **सपना** |  | noun | m | सपने |
| driver | **चालक** |  | noun | m | चालक |
| ear | **कान** |  | noun | m | कान |
| earth | **धरती** |  | noun | f | धरती |
| east | **पूर्व** |  | noun | m | पूर्व |
| education | **शिक्षा** |  | noun | f | शिक्षा |
| effort | **कोशिश** |  | noun | f | कोशिशें |
| egg | **अंडा** |  | noun | m | अंडे |
| elephant | **हाथी** |  | noun | m | हाथी |
| end | **अंत** |  | noun | m | अंत |
| engineer | **इंजीनियर** |  | noun | m | इंजीनियर |
| evening | **शाम** |  | noun | f | शामें |
| exam | **परीक्षा** |  | noun | f | परीक्षाएँ |
| eye | **आँख** |  | noun | f | आँखें |
| face | **चेहरा** |  | noun | m | चेहरे |
| factory | **कारख़ाना** |  | noun | m | कारख़ाने |
| family | **परिवार** |  | noun | m | परिवार |
| farmer | **किसान** |  | noun | m | किसान |
| father | **पिता** |  | noun | m | पिता |
| fear | **डर** |  | noun | m | डर |
| festival | **त्योहार** |  | noun | m | त्योहार |
| field | **खेत** |  | noun | m | खेत |
| film | **फ़िल्म** |  | noun | f | फ़िल्में |
| finger | **उँगली** |  | noun | f | उँगलियाँ |
| fire | **आग** |  | noun | f | आग |
| fish | **मछली** |  | noun | f | मछलियाँ |
| floor | **फ़र्श** |  | noun | m | फ़र्श |
| flour | **आटा** |  | noun | m | आटा |
| flower | **फूल** |  | noun | m | फूल |
| food | **खाना** |  | noun | m | खाना |
| foot | **पैर** |  | noun | m | पैर |
| forest | **जंगल** |  | noun | m | जंगल |
| friend | **दोस्त** |  | noun | m | दोस्त |
| fruit | **फल** |  | noun | m | फल |
| game | **खेल** |  | noun | m | खेल |
| garden | **बगीचा** |  | noun | m | बगीचे |
| girl | **लड़की** |  | noun | f | लड़कियाँ |
| goat | **बकरी** |  | noun | f | बकरियाँ |
| god | **भगवान** |  | noun | m | भगवान |
| government | **सरकार** |  | noun | f | सरकारें |
| guest | **मेहमान** |  | noun | m | मेहमान |
| hair | **बाल** |  | noun | m | बाल |
| hand | **हाथ** |  | noun | m | हाथ |
| happiness | **ख़ुशी** |  | noun | f | ख़ुशियाँ |
| head | **सिर** |  | noun | m | सिर |
| health | **स्वास्थ्य** |  | noun | m | स्वास्थ्य |
| heart | **दिल** |  | noun | m | दिल |
| help | **मदद** |  | noun | f | मदद |
| history | **इतिहास** |  | noun | m | इतिहास |
| home | **घर** |  | noun | m | घर |
| honey | **शहद** |  | noun | m | शहद |
| hope | **आशा** |  | noun | f | आशाएँ |
| horse | **घोड़ा** |  | noun | m | घोड़े |
| hospital | **अस्पताल** |  | noun | m | अस्पताल |
| hotel | **होटल** |  | noun | m | होटल |
| hour | **घंटा** |  | noun | m | घंटे |
| house | **घर** |  | noun | m | घर |
| husband | **पति** |  | noun | m | पति |
| ice | **बर्फ़** |  | noun | f | बर्फ़ |
| idea | **विचार** |  | noun | m | विचार |
| illness | **बीमारी** |  | noun | f | बीमारियाँ |
| india | **भारत** |  | noun | m | भारत |
| insect | **कीड़ा** |  | noun | m | कीड़े |
| job | **नौकरी** |  | noun | f | नौकरियाँ |
| judge | **न्यायाधीश** |  | noun | m | न्यायाधीश |
| key | **चाबी** |  | noun | f | चाबियाँ |
| king | **राजा** |  | noun | m | राजा |
| kitchen | **रसोई** |  | noun | f | रसोइयाँ |
| knife | **चाकू** |  | noun | m | चाकू |
| knowledge | **ज्ञान** |  | noun | m | ज्ञान |
| lamp | **दीपक** |  | noun | m | दीपक |
| language | **भाषा** |  | noun | f | भाषाएँ |
| law | **क़ानून** |  | noun | m | क़ानून |
| leader | **नेता** |  | noun | m | नेता |
| leaf | **पत्ता** |  | noun | m | पत्ते |
| leg | **टाँग** |  | noun | f | टाँगें |
| lemon | **नींबू** |  | noun | m | नींबू |
| lentil | **दाल** |  | noun | f | दालें |
| lesson | **पाठ** |  | noun | m | पाठ |
| letter | **चिट्ठी** |  | noun | f | चिट्ठियाँ |
| library | **पुस्तकालय** |  | noun | m | पुस्तकालय |
| life | **जीवन** |  | noun | m | जीवन |
| light | **रोशनी** |  | noun | f | रोशनी |
| lion | **शेर** |  | noun | m | शेर |
| lock | **ताला** |  | noun | m | ताले |
| love | **प्यार** |  | noun | m | प्यार |
| luck | **किस्मत** |  | noun | f | किस्मतें |
| man | **आदमी** |  | noun | m | आदमी |
| mango | **आम** |  | noun | m | आम |
| market | **बाज़ार** |  | noun | m | बाज़ार |
| marriage | **शादी** |  | noun | f | शादियाँ |
| mathematics | **गणित** |  | noun | m | गणित |
| meal | **भोजन** |  | noun | m | भोजन |
| meat | **मांस** |  | noun | m | मांस |
| medicine | **दवा** |  | noun | f | दवाएँ |
| message | **संदेश** |  | noun | m | संदेश |
| milk | **दूध** |  | noun | m | दूध |
| mind | **मन** |  | noun | m | मन |
| minute | **मिनट** |  | noun | m | मिनट |
| mistake | **ग़लती** |  | noun | f | ग़लतियाँ |
| moment | **पल** |  | noun | m | पल |
| money | **पैसा** |  | noun | m | पैसे |
| monkey | **बंदर** |  | noun | m | बंदर |
| month | **महीना** |  | noun | m | महीने |
| moon | **चाँद** |  | noun | m | चाँद |
| morning | **सुबह** |  | noun | f | सुबहें |
| mosque | **मस्जिद** |  | noun | f | मस्जिदें |
| mother | **माँ** |  | noun | f | माँएँ |
| mother tongue | **मातृभाषा** |  | noun | f | मातृभाषाएँ |
| mountain | **पहाड़** |  | noun | m | पहाड़ |
| mouse | **चूहा** |  | noun | m | चूहे |
| mouth | **मुँह** |  | noun | m | मुँह |
| museum | **संग्रहालय** |  | noun | m | संग्रहालय |
| music | **संगीत** |  | noun | m | संगीत |
| name | **नाम** |  | noun | m | नाम |
| neighbour | **पड़ोसी** |  | noun | m | पड़ोसी |
| news | **ख़बर** |  | noun | f | ख़बरें |
| night | **रात** |  | noun | f | रातें |
| north | **उत्तर** |  | noun | m | उत्तर |
| nose | **नाक** |  | noun | f | नाक |
| number | **संख्या** |  | noun | f | संख्याएँ |
| nurse | **नर्स** |  | noun | f | नर्सें |
| office | **दफ़्तर** |  | noun | m | दफ़्तर |
| officer | **अधिकारी** |  | noun | m | अधिकारी |
| oil | **तेल** |  | noun | m | तेल |
| onion | **प्याज़** |  | noun | m | प्याज़ |
| orange | **संतरा** |  | noun | m | संतरे |
| pain | **दर्द** |  | noun | m | दर्द |
| paper | **काग़ज़** |  | noun | m | काग़ज़ |
| park | **उद्यान** |  | noun | m | उद्यान |
| part | **हिस्सा** |  | noun | m | हिस्से |
| peace | **शांति** |  | noun | f | शांति |
| pen | **कलम** |  | noun | f | कलमें |
| pencil | **पेंसिल** |  | noun | f | पेंसिलें |
| people | **लोग** |  | noun | m | लोग |
| person | **व्यक्ति** |  | noun | m | व्यक्ति |
| phone | **फ़ोन** |  | noun | m | फ़ोन |
| picture | **तस्वीर** |  | noun | f | तस्वीरें |
| place | **जगह** |  | noun | f | जगहें |
| plan | **योजना** |  | noun | f | योजनाएँ |
| plate | **थाली** |  | noun | f | थालियाँ |
| player | **खिलाड़ी** |  | noun | m | खिलाड़ी |
| poet | **कवि** |  | noun | m | कवि |
| police | **पुलिस** |  | noun | f | पुलिस |
| potato | **आलू** |  | noun | m | आलू |
| prayer | **प्रार्थना** |  | noun | f | प्रार्थनाएँ |
| price | **दाम** |  | noun | m | दाम |
| problem | **समस्या** |  | noun | f | समस्याएँ |
| promise | **वादा** |  | noun | m | वादे |
| queen | **रानी** |  | noun | f | रानियाँ |
| question | **सवाल** |  | noun | m | सवाल |
| rain | **बारिश** |  | noun | f | बारिश |
| reason | **कारण** |  | noun | m | कारण |
| religion | **धर्म** |  | noun | m | धर्म |
| restaurant | **रेस्तराँ** |  | noun | m | रेस्तराँ |
| rice | **चावल** |  | noun | m | चावल |
| ring | **अंगूठी** |  | noun | f | अंगूठियाँ |
| river | **नदी** |  | noun | f | नदियाँ |
| road | **सड़क** |  | noun | f | सड़कें |
| roof | **छत** |  | noun | f | छतें |
| room | **कमरा** |  | noun | m | कमरे |
| salt | **नमक** |  | noun | m | नमक |
| sand | **रेत** |  | noun | f | रेत |
| school | **स्कूल** |  | noun | m | स्कूल |
| science | **विज्ञान** |  | noun | m | विज्ञान |
| scientist | **वैज्ञानिक** |  | noun | m | वैज्ञानिक |
| sea | **समुद्र** |  | noun | m | समुद्र |
| season | **मौसम** |  | noun | m | मौसम |
| seed | **बीज** |  | noun | m | बीज |
| shirt | **क़मीज़** |  | noun | f | क़मीज़ें |
| shoe | **जूता** |  | noun | m | जूते |
| shop | **दुकान** |  | noun | f | दुकानें |
| shopkeeper | **दुकानदार** |  | noun | m | दुकानदार |
| side | **तरफ़** |  | noun | f | तरफ़ें |
| silence | **ख़ामोशी** |  | noun | f | ख़ामोशियाँ |
| singer | **गायक** |  | noun | m | गायक |
| sister | **बहन** |  | noun | f | बहनें |
| sky | **आकाश** |  | noun | m | आकाश |
| smile | **मुस्कान** |  | noun | f | मुस्कानें |
| snake | **साँप** |  | noun | m | साँप |
| soil | **मिट्टी** |  | noun | f | मिट्टी |
| soldier | **सैनिक** |  | noun | m | सैनिक |
| son | **बेटा** |  | noun | m | बेटे |
| song | **गाना** |  | noun | m | गाने |
| sorrow | **दुख** |  | noun | m | दुख |
| south | **दक्षिण** |  | noun | m | दक्षिण |
| spice | **मसाला** |  | noun | m | मसाले |
| spoon | **चम्मच** |  | noun | m | चम्मच |
| spring | **बसंत** |  | noun | m | बसंत |
| star | **तारा** |  | noun | m | तारे |
| state | **राज्य** |  | noun | m | राज्य |
| station | **स्टेशन** |  | noun | m | स्टेशन |
| stomach | **पेट** |  | noun | m | पेट |
| stone | **पत्थर** |  | noun | m | पत्थर |
| story | **कहानी** |  | noun | f | कहानियाँ |
| street | **गली** |  | noun | f | गलियाँ |
| student | **छात्र** |  | noun | m | छात्र |
| success | **सफलता** |  | noun | f | सफलताएँ |
| sugar | **चीनी** |  | noun | f | चीनी |
| summer | **गर्मी** |  | noun | f | गर्मी |
| sun | **सूरज** |  | noun | m | सूरज |
| sweet | **मिठाई** |  | noun | f | मिठाइयाँ |
| table | **मेज़** |  | noun | f | मेज़ें |
| tea | **चाय** |  | noun | f | चाय |
| teacher | **शिक्षक** |  | noun | m | शिक्षक |
| temple | **मंदिर** |  | noun | m | मंदिर |
| ticket | **टिकट** |  | noun | m | टिकट |
| tiger | **बाघ** |  | noun | m | बाघ |
| time | **समय** |  | noun | m | समय |
| tomato | **टमाटर** |  | noun | m | टमाटर |
| tooth | **दाँत** |  | noun | m | दाँत |
| train | **ट्रेन** |  | noun | f | ट्रेनें |
| tree | **पेड़** |  | noun | m | पेड़ |
| truth | **सच** |  | noun | m | सच |
| university | **विश्वविद्यालय** |  | noun | m | विश्वविद्यालय |
| vegetable | **सब्ज़ी** |  | noun | f | सब्ज़ियाँ |
| village | **गाँव** |  | noun | m | गाँव |
| voice | **आवाज़** |  | noun | f | आवाज़ें |
| wall | **दीवार** |  | noun | f | दीवारें |
| war | **युद्ध** |  | noun | m | युद्ध |
| watch | **घड़ी** |  | noun | f | घड़ियाँ |
| water | **पानी** |  | noun | m | पानी |
| week | **हफ़्ता** |  | noun | m | हफ़्ते |
| west | **पश्चिम** |  | noun | m | पश्चिम |
| wife | **पत्नी** |  | noun | f | पत्नियाँ |
| wind | **हवा** |  | noun | f | हवाएँ |
| window | **खिड़की** |  | noun | f | खिड़कियाँ |
| winter | **सर्दी** |  | noun | f | सर्दी |
| woman | **औरत** |  | noun | f | औरतें |
| word | **शब्द** |  | noun | m | शब्द |
| work | **काम** |  | noun | m | काम |
| worker | **मज़दूर** |  | noun | m | मज़दूर |
| world | **दुनिया** |  | noun | f | दुनिया |
| writer | **लेखक** |  | noun | m | लेखक |
| year | **साल** |  | noun | m | साल |
| 0 | **शून्य** |  | num |  |  |
| 1 | **एक** |  | num |  |  |
| 10 | **दस** |  | num |  |  |
| 100 | **सौ** |  | num |  |  |
| 1000 | **हज़ार** |  | num |  |  |
| 11 | **ग्यारह** |  | num |  |  |
| 12 | **बारह** |  | num |  |  |
| 13 | **तेरह** |  | num |  |  |
| 14 | **चौदह** |  | num |  |  |
| 15 | **पंद्रह** |  | num |  |  |
| 16 | **सोलह** |  | num |  |  |
| 17 | **सत्रह** |  | num |  |  |
| 18 | **अठारह** |  | num |  |  |
| 19 | **उन्नीस** |  | num |  |  |
| 2 | **दो** |  | num |  |  |
| 20 | **बीस** |  | num |  |  |
| 3 | **तीन** |  | num |  |  |
| 30 | **तीस** |  | num |  |  |
| 4 | **चार** |  | num |  |  |
| 40 | **चालीस** |  | num |  |  |
| 5 | **पाँच** |  | num |  |  |
| 50 | **पचास** |  | num |  |  |
| 6 | **छह** |  | num |  |  |
| 60 | **साठ** |  | num |  |  |
| 7 | **सात** |  | num |  |  |
| 70 | **सत्तर** |  | num |  |  |
| 8 | **आठ** |  | num |  |  |
| 80 | **अस्सी** |  | num |  |  |
| 9 | **नौ** |  | num |  |  |
| 90 | **नब्बे** |  | num |  |  |
| eight | **आठ** |  | num |  |  |
| eleven | **ग्यारह** |  | num |  |  |
| fifty | **पचास** |  | num |  |  |
| five | **पाँच** |  | num |  |  |
| four | **चार** |  | num |  |  |
| hundred | **सौ** |  | num |  |  |
| million | **लाख** |  | num |  |  |
| nine | **नौ** |  | num |  |  |
| one | **एक** |  | num |  |  |
| seven | **सात** |  | num |  |  |
| six | **छह** |  | num |  |  |
| ten | **दस** |  | num |  |  |
| thousand | **हज़ार** |  | num |  |  |
| three | **तीन** |  | num |  |  |
| twelve | **बारह** |  | num |  |  |
| twenty | **बीस** |  | num |  |  |
| two | **दो** |  | num |  |  |
| allow | **अनुमति देना** |  | verb |  |  |
| answer | **जवाब देना** |  | verb |  |  |
| arrive | **पहुँचना** |  | verb |  |  |
| ask | **पूछना** |  | verb |  |  |
| be | **होना** |  | verb |  |  |
| begin | **शुरू करना** |  | verb |  |  |
| believe | **मानना** |  | verb |  |  |
| break | **तोड़ना** |  | verb |  |  |
| bring | **लाना** |  | verb |  |  |
| build | **बनाना** |  | verb |  |  |
| buy | **ख़रीदना** |  | verb |  |  |
| call | **बुलाना** |  | verb |  |  |
| carry | **ले जाना** |  | verb |  |  |
| change | **बदलना** |  | verb |  |  |
| clean | **साफ़ करना** |  | verb |  |  |
| climb | **चढ़ना** |  | verb |  |  |
| close | **बंद करना** |  | verb |  |  |
| come | **आना** |  | verb |  |  |
| cook | **पकाना** |  | verb |  |  |
| cost | **क़ीमत होना** |  | verb |  |  |
| cry | **रोना** |  | verb |  |  |
| cut | **काटना** |  | verb |  |  |
| dance | **नाचना** |  | verb |  |  |
| die | **मरना** |  | verb |  |  |
| do | **करना** |  | verb |  |  |
| drink | **पीना** |  | verb |  |  |
| drive | **चलाना** |  | verb |  |  |
| eat | **खाना** |  | verb |  |  |
| enter | **घुसना** |  | verb |  |  |
| fall | **गिरना** |  | verb |  |  |
| find | **ढूँढ़ना** |  | verb |  |  |
| finish | **ख़त्म करना** |  | verb |  |  |
| fix | **ठीक करना** |  | verb |  |  |
| fly | **उड़ना** |  | verb |  |  |
| forget | **भूलना** |  | verb |  |  |
| give | **देना** |  | verb |  |  |
| go | **जाना** |  | verb |  |  |
| grow | **बढ़ना** |  | verb |  |  |
| hate | **नफ़रत करना** |  | verb |  |  |
| have | **रखना** |  | verb |  |  |
| hear | **सुनना** |  | verb |  |  |
| help | **मदद करना** |  | verb |  |  |
| hold | **पकड़ना** |  | verb |  |  |
| hope | **आशा करना** |  | verb |  |  |
| keep | **रखना** |  | verb |  |  |
| kill | **मारना** |  | verb |  |  |
| know | **जानना** |  | verb |  |  |
| laugh | **हँसना** |  | verb |  |  |
| learn | **सीखना** |  | verb |  |  |
| leave | **छोड़ना** |  | verb |  |  |
| like | **पसंद करना** |  | verb |  |  |
| listen | **सुनना** |  | verb |  |  |
| live | **रहना** |  | verb |  |  |
| look | **देखना** |  | verb |  |  |
| lose | **खोना** |  | verb |  |  |
| love | **प्यार करना** |  | verb |  |  |
| make | **बनाना** |  | verb |  |  |
| meet | **मिलना** |  | verb |  |  |
| move | **हिलना** |  | verb |  |  |
| need | **चाहना** |  | verb |  |  |
| open | **खोलना** |  | verb |  |  |
| pay | **चुकाना** |  | verb |  |  |
| plan | **योजना बनाना** |  | verb |  |  |
| play | **खेलना** |  | verb |  |  |
| promise | **वादा करना** |  | verb |  |  |
| pull | **खींचना** |  | verb |  |  |
| push | **धकेलना** |  | verb |  |  |
| put | **रखना** |  | verb |  |  |
| rain | **बरसना** |  | verb |  |  |
| read | **पढ़ना** |  | verb |  |  |
| remember | **याद करना** |  | verb |  |  |
| rest | **आराम करना** |  | verb |  |  |
| return | **लौटना** |  | verb |  |  |
| rise | **उगना** |  | verb |  |  |
| run | **दौड़ना** |  | verb |  |  |
| say | **कहना** |  | verb |  |  |
| see | **देखना** |  | verb |  |  |
| sell | **बेचना** |  | verb |  |  |
| send | **भेजना** |  | verb |  |  |
| show | **दिखाना** |  | verb |  |  |
| sing | **गाना** |  | verb |  |  |
| sit | **बैठना** |  | verb |  |  |
| sleep | **सोना** |  | verb |  |  |
| smile | **मुस्कुराना** |  | verb |  |  |
| speak | **बोलना** |  | verb |  |  |
| stand | **खड़ा होना** |  | verb |  |  |
| start | **शुरू करना** |  | verb |  |  |
| stop | **रुकना** |  | verb |  |  |
| study | **पढ़ना** |  | verb |  |  |
| swim | **तैरना** |  | verb |  |  |
| take | **लेना** |  | verb |  |  |
| talk | **बात करना** |  | verb |  |  |
| teach | **पढ़ाना** |  | verb |  |  |
| tell | **बताना** |  | verb |  |  |
| thank | **धन्यवाद देना** |  | verb |  |  |
| think | **सोचना** |  | verb |  |  |
| travel | **यात्रा करना** |  | verb |  |  |
| try | **कोशिश करना** |  | verb |  |  |
| turn | **मुड़ना** |  | verb |  |  |
| understand | **समझना** |  | verb |  |  |
| use | **इस्तेमाल करना** |  | verb |  |  |
| wait | **इंतज़ार करना** |  | verb |  |  |
| wake | **जागना** |  | verb |  |  |
| walk | **चलना** |  | verb |  |  |
| want | **चाहना** |  | verb |  |  |
| wash | **धोना** |  | verb |  |  |
| watch | **देखना** |  | verb |  |  |
| wear | **पहनना** |  | verb |  |  |
| win | **जीतना** |  | verb |  |  |
| wish | **कामना करना** |  | verb |  |  |
| work | **काम करना** |  | verb |  |  |
| write | **लिखना** |  | verb |  |  |

---

## Part 3 · Words, Hindi → English

The reverse dictionary is explicit, not derived: every Hindi headword with its English sense. Rows marked *hindi-first* are words English needs a phrase for.

| Hindi | Roman | English | Part of speech | Gender | Plural | Source |
|---|---|---|---|---|---|---|
| **अंगूठी** | aṃgūṭhī | ring | noun | f | अंगूठियाँ | forward |
| **अंग्रेज़ी** | aṃgrezī | English | adj |  |  | forward |
| **अंडा** | aṃḍā | egg | noun | m | अंडे | forward |
| **अंत** | aṃt | end | noun | m | अंत | forward |
| **अंदर** | aṃdar | inside | adv |  |  | forward |
| **अंधेरा** | aṃdherā | darkness | noun | m | अंधेरा | forward |
| **अकेले** | akele | alone | adv |  |  | forward |
| **अक्सर** | aksar | often | adv |  |  | forward |
| **अगर** | agar | if | conj |  |  | forward |
| **अगला** | agalā | next | adj |  |  | forward |
| **अच्छा** | acchā | good | adj |  |  | forward |
| **अच्छी तरह** | acchī tarah | well | adv |  |  | forward |
| **अठारह** | aṭhārah | 18 | num |  |  | forward |
| **अदा** | adā | grace, manner | noun | f | अदाएँ | hindi-first |
| **अधिकारी** | adhikārī | officer | noun | m | अधिकारी | forward |
| **अनर्थ** | anartha | meaninglessness, mischief, ruin | noun | m | अनर्थ | hindi-first |
| **अनुमति देना** | anumati denā | allow | verb |  |  | forward |
| **अनुवाद** | anuvād | translation | noun | m | अनुवाद | hindi-first |
| **अनेकार्थी** | anekārthī | polysemous word | noun | m | अनेकार्थी | hindi-first |
| **अनोखा** | anokhā | unusual, one of a kind | adj | m |  | hindi-first |
| **अन्य** | anya | other | adj |  |  | forward |
| **अपना** | apanā | own | adj |  |  | forward |
| **अपनापन** | apanāpan | a sense of belonging | noun | m | अपनापन | hindi-first |
| **अब** | ab | now | adv |  |  | forward |
| **अभिधा** | abhidhā | literal meaning | noun | f | अभिधाएँ | hindi-first |
| **अमीर** | amīr | rich | adj |  |  | forward |
| **अर्थ** | artha | meaning, sense, wealth | noun | m | अर्थ | hindi-first |
| **अर्थांतर** | arthāṃtar | shift of meaning | noun | m | अर्थांतर | hindi-first |
| **अलग** | alag | different | adj |  |  | forward |
| **अलविदा** | alavidā | goodbye | interj | m |  | hindi-first |
| **असंभव** | asṃbhav | impossible | adj |  |  | forward |
| **असली** | asalī | real | adj |  |  | forward |
| **अस्पताल** | aspatāl | hospital | noun | m | अस्पताल | forward |
| **अस्सी** | assī | 80 | num |  |  | forward |
| **आँख** | ām̐kh | eye | noun | f | आँखें | forward |
| **आकाश** | ākāś | sky | noun | m | आकाश | forward |
| **आख़िरी** | āḵẖirī | last | adj |  |  | forward |
| **आग** | āg | fire | noun | f | आग | forward |
| **आज** | āj | today | adv |  |  | forward |
| **आज़ाद** | āzād | free | adj |  |  | forward |
| **आटा** | āṭā | flour | noun | m | आटा | forward |
| **आठ** | āṭh | 8 | num |  |  | forward |
| **आठ** | āṭh | eight | num |  |  | forward |
| **आदमी** | ādamī | man | noun | m | आदमी | forward |
| **आधा** | ādhā | half | adj |  |  | forward |
| **आना** | ānā | come | verb |  |  | forward |
| **आम** | ām | mango | noun | m | आम | forward |
| **आम** | ām | common, ordinary | adj | m |  | hindi-first |
| **आराम करना** | ārām karanā | rest | verb |  |  | forward |
| **आलसी** | ālasī | lazy | adj |  |  | forward |
| **आलू** | ālū | potato | noun | m | आलू | forward |
| **आवाज़** | āvāz | voice | noun | f | आवाज़ें | forward |
| **आशा** | āśā | hope | noun | f | आशाएँ | forward |
| **आशा करना** | āśā karanā | hope | verb |  |  | forward |
| **आशीर्वाद** | āśīrvād | blessing | noun | m | आशीर्वाद | hindi-first |
| **आसान** | āsān | easy | adj |  |  | forward |
| **इंजीनियर** | iṃjīniyar | engineer | noun | m | इंजीनियर | forward |
| **इंतज़ाम** | iṃtazām | arrangement, management | noun | m | इंतज़ाम | hindi-first |
| **इंतज़ार** | iṃtazār | wait | noun | m | इंतज़ार | hindi-first |
| **इंतज़ार करना** | iṃtazār karanā | wait | verb |  |  | forward |
| **इतिहास** | itihās | history | noun | m | इतिहास | forward |
| **इसलिए** | isalie | so | conj |  |  | forward |
| **इस्तेमाल करना** | istemāl karanā | use | verb |  |  | forward |
| **ईमानदार** | īmānadār | honest | adj |  |  | forward |
| **उँगली** | um̐galī | finger | noun | f | उँगलियाँ | forward |
| **उगना** | uganā | rise | verb |  |  | forward |
| **उच्चारण** | uccāraṇ | pronunciation | noun | m | उच्चारण | hindi-first |
| **उड़ना** | uṛanā | fly | verb |  |  | forward |
| **उत्तर** | uttar | north | noun | m | उत्तर | forward |
| **उत्सुकता** | utsukatā | eagerness | noun | f | उत्सुकताएँ | hindi-first |
| **उद्यान** | udyān | park | noun | m | उद्यान | forward |
| **उन्नीस** | unnīs | 19 | num |  |  | forward |
| **उपमा** | upamā | simile | noun | f | उपमाएँ | hindi-first |
| **उम्र** | umra | age | noun | f | उम्रें | forward |
| **ऊँचा** | ūm̐cā | high | adj |  |  | forward |
| **ऊपर** | ūpar | up | adv |  |  | forward |
| **एक** | ek | 1 | num |  |  | forward |
| **एक** | ek | one | num |  |  | forward |
| **और** | aur | and | conj |  |  | forward |
| **औरत** | aurat | woman | noun | f | औरतें | forward |
| **कंपनी** | kṃpanī | company | noun | f | कंपनियाँ | forward |
| **कंप्यूटर** | kṃpyūṭar | computer | noun | m | कंप्यूटर | forward |
| **कक्षा** | kakṣā | class | noun | f | कक्षाएँ | forward |
| **कठिन** | kaṭhin | hard | adj |  |  | forward |
| **कड़वा** | kaṛavā | bitter | adj |  |  | forward |
| **कपड़ा** | kapaṛā | cloth | noun | m | कपड़े | forward |
| **कभी नहीं** | kabhī nahīṃ | never | adv |  |  | forward |
| **कभी-कभी** | kabhī-kabhī | sometimes | adv |  |  | forward |
| **कम** | kam | less | adv |  |  | forward |
| **कमज़ोर** | kamazor | weak | adj |  |  | forward |
| **कमरा** | kamarā | room | noun | m | कमरे | forward |
| **करना** | karanā | do | verb |  |  | forward |
| **कल** | kal | tomorrow | adv |  |  | forward |
| **कल** | kal | yesterday | adv |  |  | forward |
| **कलम** | kalam | pen | noun | f | कलमें | forward |
| **कला** | kalā | art | noun | f | कलाएँ | forward |
| **कवि** | kavi | poet | noun | m | कवि | forward |
| **कसम** | kasam | oath | noun | f | कसमें | hindi-first |
| **कहना** | kahanā | say | verb |  |  | forward |
| **कहानी** | kahānī | story | noun | f | कहानियाँ | forward |
| **कहावत** | kahāvat | proverb, saying | noun | f | कहावतें | hindi-first |
| **क़मीज़** | qamīz | shirt | noun | f | क़मीज़ें | forward |
| **क़ानून** | qānūn | law | noun | m | क़ानून | forward |
| **क़ीमत होना** | qīmat honā | cost | verb |  |  | forward |
| **काग़ज़** | kāġaz | paper | noun | m | काग़ज़ | forward |
| **काटना** | kāṭanā | cut | verb |  |  | forward |
| **कान** | kān | ear | noun | m | कान | forward |
| **काफ़ी** | kāfī | enough | adv |  |  | forward |
| **काफ़ी** | kāfī | quite | adv |  |  | forward |
| **काम** | kām | work | noun | m | काम | forward |
| **काम करना** | kām karanā | work | verb |  |  | forward |
| **कामना करना** | kāmanā karanā | wish | verb |  |  | forward |
| **कार** | kār | car | noun | f | कारें | forward |
| **कारख़ाना** | kāraḵẖānā | factory | noun | m | कारख़ाने | forward |
| **कारण** | kāraṇ | reason | noun | m | कारण | forward |
| **काला** | kālā | black | adj |  |  | forward |
| **किताब** | kitāb | book | noun | f | किताबें | forward |
| **किसान** | kisān | farmer | noun | m | किसान | forward |
| **किस्मत** | kismat | luck | noun | f | किस्मतें | forward |
| **कीड़ा** | kīṛā | insect | noun | m | कीड़े | forward |
| **कुछ** | kuch | few | adj |  |  | forward |
| **कुत्ता** | kuttā | dog | noun | m | कुत्ते | forward |
| **कुर्सी** | kursī | chair | noun | f | कुर्सियाँ | forward |
| **कृपया** | kr̥payā | please | adv |  |  | forward |
| **कृपा** | kr̥pā | grace, kindness | noun | f | कृपा | hindi-first |
| **केला** | kelā | banana | noun | m | केले | forward |
| **कॉफ़ी** | kŏfī | coffee | noun | f | कॉफ़ी | forward |
| **कॉलेज** | kŏlej | college | noun | m | कॉलेज | forward |
| **कोशिश** | kośiś | effort | noun | f | कोशिशें | forward |
| **कोशिश करना** | kośiś karanā | try | verb |  |  | forward |
| **क्योंकि** | kyoṃki | because | conj |  |  | forward |
| **क्षमा** | kṣamā | forgiveness | noun | f | क्षमा | hindi-first |
| **खट्टा** | khaṭṭā | sour | adj |  |  | forward |
| **खड़ा होना** | khaṛā honā | stand | verb |  |  | forward |
| **ख़तरनाक** | ḵẖataranāk | dangerous | adj |  |  | forward |
| **ख़त्म करना** | ḵẖatma karanā | finish | verb |  |  | forward |
| **ख़बर** | ḵẖabar | news | noun | f | ख़बरें | forward |
| **ख़रीदना** | ḵẖarīdanā | buy | verb |  |  | forward |
| **ख़ामोशी** | ḵẖāmośī | silence | noun | f | ख़ामोशियाँ | forward |
| **ख़ाली** | ḵẖālī | empty | adj |  |  | forward |
| **ख़ास** | ḵẖās | special | adj | m |  | hindi-first |
| **ख़ुश** | ḵẖuś | happy | adj |  |  | forward |
| **ख़ुशी** | ḵẖuśī | happiness | noun | f | ख़ुशियाँ | forward |
| **खाना** | khānā | food | noun | m | खाना | forward |
| **खाना** | khānā | eat | verb |  |  | forward |
| **खिड़की** | khiṛakī | window | noun | f | खिड़कियाँ | forward |
| **खिलाड़ी** | khilāṛī | player | noun | m | खिलाड़ी | forward |
| **खींचना** | khīṃcanā | pull | verb |  |  | forward |
| **खुला** | khulā | open | adj |  |  | forward |
| **खून** | khūn | blood | noun | m | खून | forward |
| **खेत** | khet | field | noun | m | खेत | forward |
| **खेल** | khel | game | noun | m | खेल | forward |
| **खेलना** | khelanā | play | verb |  |  | forward |
| **खोना** | khonā | lose | verb |  |  | forward |
| **खोलना** | kholanā | open | verb |  |  | forward |
| **गंदा** | gṃdā | dirty | adj |  |  | forward |
| **गणित** | gaṇit | mathematics | noun | m | गणित | forward |
| **गरम** | garam | hot | adj |  |  | forward |
| **गर्मी** | garmī | summer | noun | f | गर्मी | forward |
| **गर्वित** | garvit | proud | adj |  |  | forward |
| **गली** | galī | street | noun | f | गलियाँ | forward |
| **गहरा** | gaharā | deep | adj |  |  | forward |
| **ग़रीब** | ġarīb | poor | adj |  |  | forward |
| **ग़लत** | ġalat | wrong | adj |  |  | forward |
| **ग़लती** | ġalatī | mistake | noun | f | ग़लतियाँ | forward |
| **गाँव** | gām̐v | village | noun | m | गाँव | forward |
| **गाना** | gānā | song | noun | m | गाने | forward |
| **गाना** | gānā | sing | verb |  |  | forward |
| **गाय** | gāy | cow | noun | f | गायें | forward |
| **गायक** | gāyak | singer | noun | m | गायक | forward |
| **गिरना** | giranā | fall | verb |  |  | forward |
| **गीला** | gīlā | wet | adj |  |  | forward |
| **गुलाबी** | gulābī | pink | adj |  |  | forward |
| **ग्यारह** | gyārah | 11 | num |  |  | forward |
| **ग्यारह** | gyārah | eleven | num |  |  | forward |
| **घंटा** | ghṃṭā | hour | noun | m | घंटे | forward |
| **घड़ी** | ghaṛī | watch | noun | f | घड़ियाँ | forward |
| **घमंड** | ghamṃḍ | arrogance | noun | m | घमंड | hindi-first |
| **घर** | ghar | house | noun | m | घर | forward |
| **घर** | ghar | home | noun | m | घर | forward |
| **घुसना** | ghusanā | enter | verb |  |  | forward |
| **घोड़ा** | ghoṛā | horse | noun | m | घोड़े | forward |
| **चढ़ना** | caṛhanā | climb | verb |  |  | forward |
| **चतुर** | catur | clever | adj |  |  | forward |
| **चमकीला** | camakīlā | bright | adj |  |  | forward |
| **चम्मच** | cammac | spoon | noun | m | चम्मच | forward |
| **चलना** | calanā | walk | verb |  |  | forward |
| **चलाना** | calānā | drive | verb |  |  | forward |
| **चाँद** | cām̐d | moon | noun | m | चाँद | forward |
| **चाकू** | cākū | knife | noun | m | चाकू | forward |
| **चाबी** | cābī | key | noun | f | चाबियाँ | forward |
| **चाय** | cāy | tea | noun | f | चाय | forward |
| **चार** | cār | 4 | num |  |  | forward |
| **चार** | cār | four | num |  |  | forward |
| **चालक** | cālak | driver | noun | m | चालक | forward |
| **चालीस** | cālīs | 40 | num |  |  | forward |
| **चावल** | cāval | rice | noun | m | चावल | forward |
| **चाहना** | cāhanā | want | verb |  |  | forward |
| **चाहना** | cāhanā | need | verb |  |  | forward |
| **चिंता** | ciṃtā | worry | noun | f | चिंताएँ | hindi-first |
| **चिट्ठी** | ciṭṭhī | letter | noun | f | चिट्ठियाँ | forward |
| **चीनी** | cīnī | sugar | noun | f | चीनी | forward |
| **चुकाना** | cukānā | pay | verb |  |  | forward |
| **चूहा** | cūhā | mouse | noun | m | चूहे | forward |
| **चेहरा** | ceharā | face | noun | m | चेहरे | forward |
| **चौकस** | caukas | alert | adj | m |  | hindi-first |
| **चौदह** | caudah | 14 | num |  |  | forward |
| **छत** | chat | roof | noun | f | छतें | forward |
| **छह** | chah | 6 | num |  |  | forward |
| **छह** | chah | six | num |  |  | forward |
| **छात्र** | chātra | student | noun | m | छात्र | forward |
| **छोटा** | choṭā | small | adj |  |  | forward |
| **छोटा** | choṭā | short | adj |  |  | forward |
| **छोड़ना** | choṛanā | leave | verb |  |  | forward |
| **जंगल** | jṃgal | forest | noun | m | जंगल | forward |
| **जगह** | jagah | place | noun | f | जगहें | forward |
| **जन्मदिन** | janmadin | birthday | noun | m | जन्मदिन | forward |
| **जबकि** | jabaki | while | conj |  |  | forward |
| **जल्द** | jalda | soon | adv |  |  | forward |
| **जल्दी** | jaldī | quickly | adv |  |  | forward |
| **जल्दी** | jaldī | early | adv |  |  | forward |
| **जवान** | javān | young | adj |  |  | forward |
| **जवाब** | javāb | answer | noun | m | जवाब | forward |
| **जवाब देना** | javāb denā | answer | verb |  |  | forward |
| **ज़रूरी** | zarūrī | important | adj |  |  | forward |
| **ज़्यादा** | zyādā | more | adv |  |  | forward |
| **जागना** | jāganā | wake | verb |  |  | forward |
| **जानना** | jānanā | know | verb |  |  | forward |
| **जानवर** | jānavar | animal | noun | m | जानवर | forward |
| **जाना** | jānā | go | verb |  |  | forward |
| **जिज्ञासा** | jijñāsā | curiosity | noun | f | जिज्ञासाएँ | hindi-first |
| **जीतना** | jītanā | win | verb |  |  | forward |
| **जीवन** | jīvan | life | noun | m | जीवन | forward |
| **जुगाड़** | jugāṛ | a workaround, a jugaad | noun | m | जुगाड़ | hindi-first |
| **जूता** | jūtā | shoe | noun | m | जूते | forward |
| **ज्ञान** | jñān | knowledge | noun | m | ज्ञान | forward |
| **झिझक** | jhijhak | hesitation | noun | f | झिझक | hindi-first |
| **टमाटर** | ṭamāṭar | tomato | noun | m | टमाटर | forward |
| **टाँग** | ṭām̐g | leg | noun | f | टाँगें | forward |
| **टिकट** | ṭikaṭ | ticket | noun | m | टिकट | forward |
| **ट्रेन** | ṭren | train | noun | f | ट्रेनें | forward |
| **ठंडा** | ṭhṃḍā | cold | adj |  |  | forward |
| **ठहराव** | ṭhaharāv | poise, stillness | noun | m | ठहराव | hindi-first |
| **ठीक** | ṭhīk | fine | adj |  |  | forward |
| **ठीक करना** | ṭhīk karanā | fix | verb |  |  | forward |
| **डर** | ḍar | fear | noun | m | डर | forward |
| **डरा** | ḍarā | afraid | adj |  |  | forward |
| **डिब्बा** | ḍibbā | box | noun | m | डिब्बे | forward |
| **डॉक्टर** | ḍŏkṭar | doctor | noun | m | डॉक्टर | forward |
| **ढूँढ़ना** | ḍhūm̐ṛhanā | find | verb |  |  | forward |
| **तकलीफ़** | takalīf | trouble, hardship | noun | f | तकलीफ़ें | hindi-first |
| **तब** | tab | then | adv |  |  | forward |
| **तरफ़** | taraf | side | noun | f | तरफ़ें | forward |
| **तस्वीर** | tasvīr | picture | noun | f | तस्वीरें | forward |
| **ताज़ा** | tāzā | fresh | adj |  |  | forward |
| **तारा** | tārā | star | noun | m | तारे | forward |
| **ताला** | tālā | lock | noun | m | ताले | forward |
| **तीखा** | tīkhā | spicy | adj |  |  | forward |
| **तीन** | tīn | 3 | num |  |  | forward |
| **तीन** | tīn | three | num |  |  | forward |
| **तीस** | tīs | 30 | num |  |  | forward |
| **तेज़** | tez | fast | adj |  |  | forward |
| **तेज़** | tez | quick | adj |  |  | forward |
| **तेरह** | terah | 13 | num |  |  | forward |
| **तेल** | tel | oil | noun | m | तेल | forward |
| **तैयार** | taiyār | ready | adj |  |  | forward |
| **तैरना** | tairanā | swim | verb |  |  | forward |
| **तोड़ना** | toṛanā | break | verb |  |  | forward |
| **त्योहार** | tyohār | festival | noun | m | त्योहार | forward |
| **थका** | thakā | tired | adj |  |  | forward |
| **थाली** | thālī | plate | noun | f | थालियाँ | forward |
| **थैला** | thailā | bag | noun | m | थैले | forward |
| **थोड़ा** | thoṛā | little | adj |  |  | forward |
| **दक्षिण** | dakṣiṇ | south | noun | m | दक्षिण | forward |
| **दफ़्तर** | daftar | office | noun | m | दफ़्तर | forward |
| **दयालु** | dayālu | kind | adj |  |  | forward |
| **दरवाज़ा** | daravāzā | door | noun | m | दरवाज़े | forward |
| **दर्द** | darda | pain | noun | m | दर्द | forward |
| **दवा** | davā | medicine | noun | f | दवाएँ | forward |
| **दस** | das | 10 | num |  |  | forward |
| **दस** | das | ten | num |  |  | forward |
| **दाँत** | dām̐t | tooth | noun | m | दाँत | forward |
| **दाम** | dām | price | noun | m | दाम | forward |
| **दाल** | dāl | lentil | noun | f | दालें | forward |
| **दिखाना** | dikhānā | show | verb |  |  | forward |
| **दिन** | din | day | noun | m | दिन | forward |
| **दिल** | dil | heart | noun | m | दिल | forward |
| **दीपक** | dīpak | lamp | noun | m | दीपक | forward |
| **दीवार** | dīvār | wall | noun | f | दीवारें | forward |
| **दुआ** | duā | prayer, good wish | noun | f | दुआएँ | hindi-first |
| **दुकान** | dukān | shop | noun | f | दुकानें | forward |
| **दुकानदार** | dukānadār | shopkeeper | noun | m | दुकानदार | forward |
| **दुख** | dukh | sorrow | noun | m | दुख | forward |
| **दुखी** | dukhī | sad | adj |  |  | forward |
| **दुनिया** | duniyā | world | noun | f | दुनिया | forward |
| **दूध** | dūdh | milk | noun | m | दूध | forward |
| **दूर** | dūr | far | adj |  |  | forward |
| **देखना** | dekhanā | see | verb |  |  | forward |
| **देखना** | dekhanā | look | verb |  |  | forward |
| **देखना** | dekhanā | watch | verb |  |  | forward |
| **देना** | denā | give | verb |  |  | forward |
| **देर** | der | late | adv |  |  | forward |
| **देश** | deś | country | noun | m | देश | forward |
| **दो** | do | 2 | num |  |  | forward |
| **दो** | do | two | num |  |  | forward |
| **दोपहर** | dopahar | afternoon | noun | f | दोपहरें | forward |
| **दोस्त** | dosta | friend | noun | m | दोस्त | forward |
| **दौड़ना** | dauṛanā | run | verb |  |  | forward |
| **धकेलना** | dhakelanā | push | verb |  |  | forward |
| **धन्यवाद** | dhanyavād | thank you | interj | m |  | hindi-first |
| **धन्यवाद देना** | dhanyavād denā | thank | verb |  |  | forward |
| **धरती** | dharatī | earth | noun | f | धरती | forward |
| **धर्म** | dharma | religion | noun | m | धर्म | forward |
| **धीमा** | dhīmā | slow | adj |  |  | forward |
| **धीरे** | dhīre | slowly | adv |  |  | forward |
| **धोना** | dhonā | wash | verb |  |  | forward |
| **नज़ाकत** | nazākat | delicacy, finesse | noun | f | नज़ाकत | hindi-first |
| **नदी** | nadī | river | noun | f | नदियाँ | forward |
| **नफ़रत करना** | nafarat karanā | hate | verb |  |  | forward |
| **नब्बे** | nabbe | 90 | num |  |  | forward |
| **नमक** | namak | salt | noun | m | नमक | forward |
| **नमस्ते** | namaste | hello, greetings | interj | m |  | hindi-first |
| **नया** | nayā | new | adj |  |  | forward |
| **नरम** | naram | soft | adj |  |  | forward |
| **नर्स** | narsa | nurse | noun | f | नर्सें | forward |
| **नाक** | nāk | nose | noun | f | नाक | forward |
| **नाचना** | nācanā | dance | verb |  |  | forward |
| **नाम** | nām | name | noun | m | नाम | forward |
| **नारंगी** | nārṃgī | orange | adj |  |  | forward |
| **नाराज़** | nārāz | angry | adj |  |  | forward |
| **नाव** | nāv | boat | noun | f | नावें | forward |
| **नाश्ता** | nāśtā | breakfast | noun | m | नाश्ते | forward |
| **निरर्थक** | nirarthak | meaningless | adj | m |  | hindi-first |
| **निश्चित** | niścit | sure | adj |  |  | forward |
| **नींबू** | nīṃbū | lemon | noun | m | नींबू | forward |
| **नीचा** | nīcā | low | adj |  |  | forward |
| **नीचे** | nīce | down | adv |  |  | forward |
| **नीला** | nīlā | blue | adj |  |  | forward |
| **नेता** | netā | leader | noun | m | नेता | forward |
| **नौ** | nau | 9 | num |  |  | forward |
| **नौ** | nau | nine | num |  |  | forward |
| **नौकरी** | naukarī | job | noun | f | नौकरियाँ | forward |
| **न्यायाधीश** | nyāyādhīś | judge | noun | m | न्यायाधीश | forward |
| **पंद्रह** | pṃdrah | 15 | num |  |  | forward |
| **पकड़ना** | pakaṛanā | hold | verb |  |  | forward |
| **पकाना** | pakānā | cook | verb |  |  | forward |
| **पक्षी** | pakṣī | bird | noun | m | पक्षी | forward |
| **पचास** | pacās | 50 | num |  |  | forward |
| **पचास** | pacās | fifty | num |  |  | forward |
| **पड़ोसी** | paṛosī | neighbour | noun | m | पड़ोसी | forward |
| **पढ़ना** | paṛhanā | read | verb |  |  | forward |
| **पढ़ना** | paṛhanā | study | verb |  |  | forward |
| **पढ़ाना** | paṛhānā | teach | verb |  |  | forward |
| **पतला** | patalā | thin | adj |  |  | forward |
| **पति** | pati | husband | noun | m | पति | forward |
| **पत्ता** | pattā | leaf | noun | m | पत्ते | forward |
| **पत्थर** | patthar | stone | noun | m | पत्थर | forward |
| **पत्नी** | patnī | wife | noun | f | पत्नियाँ | forward |
| **परंपरा** | parṃparā | tradition | noun | f | परंपराएँ | hindi-first |
| **परिवार** | parivār | family | noun | m | परिवार | forward |
| **परीक्षा** | parīkṣā | exam | noun | f | परीक्षाएँ | forward |
| **पर्यायवाची** | paryāyavācī | synonym | noun | m | पर्यायवाची | hindi-first |
| **पल** | pal | moment | noun | m | पल | forward |
| **पश्चिम** | paścim | west | noun | m | पश्चिम | forward |
| **पसंद करना** | pasṃd karanā | like | verb |  |  | forward |
| **पहनना** | pahananā | wear | verb |  |  | forward |
| **पहला** | pahalā | first | adj |  |  | forward |
| **पहले ही** | pahale hī | already | adv |  |  | forward |
| **पहाड़** | pahāṛ | mountain | noun | m | पहाड़ | forward |
| **पहुँचना** | pahum̐canā | arrive | verb |  |  | forward |
| **पाँच** | pām̐c | 5 | num |  |  | forward |
| **पाँच** | pām̐c | five | num |  |  | forward |
| **पाठ** | pāṭh | lesson | noun | m | पाठ | forward |
| **पानी** | pānī | water | noun | m | पानी | forward |
| **पास** | pās | near | adj |  |  | forward |
| **पिता** | pitā | father | noun | m | पिता | forward |
| **पीना** | pīnā | drink | verb |  |  | forward |
| **पीला** | pīlā | yellow | adj |  |  | forward |
| **पुराना** | purānā | old | adj |  |  | forward |
| **पुल** | pul | bridge | noun | m | पुल | forward |
| **पुलिस** | pulis | police | noun | f | पुलिस | forward |
| **पुस्तकालय** | pustakālay | library | noun | m | पुस्तकालय | forward |
| **पूछना** | pūchanā | ask | verb |  |  | forward |
| **पूरा** | pūrā | whole | adj |  |  | forward |
| **पूर्व** | pūrva | east | noun | m | पूर्व | forward |
| **पेंसिल** | peṃsil | pencil | noun | f | पेंसिलें | forward |
| **पेट** | peṭ | stomach | noun | m | पेट | forward |
| **पेड़** | peṛ | tree | noun | m | पेड़ | forward |
| **पैर** | pair | foot | noun | m | पैर | forward |
| **पैसा** | paisā | money | noun | m | पैसे | forward |
| **प्याज़** | pyāz | onion | noun | m | प्याज़ | forward |
| **प्यार** | pyār | love | noun | m | प्यार | forward |
| **प्यार करना** | pyār karanā | love | verb |  |  | forward |
| **प्याला** | pyālā | cup | noun | m | प्याले | forward |
| **प्यासा** | pyāsā | thirsty | adj |  |  | forward |
| **प्रसन्न** | prasanna | glad | adj |  |  | forward |
| **प्रसिद्ध** | prasiddha | famous | adj |  |  | forward |
| **प्रार्थना** | prārthanā | prayer | noun | f | प्रार्थनाएँ | forward |
| **फल** | phal | fruit | noun | m | फल | forward |
| **फ़र्श** | farśa | floor | noun | m | फ़र्श | forward |
| **फ़िल्म** | filma | film | noun | f | फ़िल्में | forward |
| **फ़ोन** | fon | phone | noun | m | फ़ोन | forward |
| **फिर** | phir | again | adv |  |  | forward |
| **फूल** | phūl | flower | noun | m | फूल | forward |
| **बंद करना** | bṃd karanā | close | verb |  |  | forward |
| **बंदर** | bṃdar | monkey | noun | m | बंदर | forward |
| **बंदोबस्त** | bṃdobasta | arrangement | noun | m | बंदोबस्त | hindi-first |
| **बकरी** | bakarī | goat | noun | f | बकरियाँ | forward |
| **बगीचा** | bagīcā | garden | noun | m | बगीचे | forward |
| **बच्चा** | baccā | child | noun | m | बच्चे | forward |
| **बड़ा** | baṛā | big | adj |  |  | forward |
| **बढ़ना** | baṛhanā | grow | verb |  |  | forward |
| **बताना** | batānā | tell | verb |  |  | forward |
| **बदलना** | badalanā | change | verb |  |  | forward |
| **बदसूरत** | badasūrat | ugly | adj |  |  | forward |
| **बनाना** | banānā | make | verb |  |  | forward |
| **बनाना** | banānā | build | verb |  |  | forward |
| **बरसना** | barasanā | rain | verb |  |  | forward |
| **बर्फ़** | barf | ice | noun | f | बर्फ़ | forward |
| **बस** | bas | bus | noun | f | बसें | forward |
| **बसंत** | basṃt | spring | noun | m | बसंत | forward |
| **बहन** | bahan | sister | noun | f | बहनें | forward |
| **बहादुर** | bahādur | brave | adj |  |  | forward |
| **बहाना** | bahānā | excuse, pretext | noun | m | बहाने | hindi-first |
| **बहुत** | bahut | many | adj |  |  | forward |
| **बहुत** | bahut | very | adv |  |  | forward |
| **बहुत** | bahut | much | adv |  |  | forward |
| **बाघ** | bāgh | tiger | noun | m | बाघ | forward |
| **बाज़ार** | bāzār | market | noun | m | बाज़ार | forward |
| **बात करना** | bāt karanā | talk | verb |  |  | forward |
| **बाद में** | bād meṃ | later | adv |  |  | forward |
| **बादल** | bādal | cloud | noun | m | बादल | forward |
| **बारह** | bārah | 12 | num |  |  | forward |
| **बारह** | bārah | twelve | num |  |  | forward |
| **बारिश** | bāriś | rain | noun | f | बारिश | forward |
| **बाल** | bāl | hair | noun | m | बाल | forward |
| **बाहर** | bāhar | outside | adv |  |  | forward |
| **बिल्ली** | billī | cat | noun | f | बिल्लियाँ | forward |
| **बिस्तर** | bistar | bed | noun | m | बिस्तर | forward |
| **बीज** | bīj | seed | noun | m | बीज | forward |
| **बीमार** | bīmār | sick | adj |  |  | forward |
| **बीमारी** | bīmārī | illness | noun | f | बीमारियाँ | forward |
| **बीस** | bīs | 20 | num |  |  | forward |
| **बीस** | bīs | twenty | num |  |  | forward |
| **बुरा** | burā | bad | adj |  |  | forward |
| **बुलाना** | bulānā | call | verb |  |  | forward |
| **बेक़सूर** | beqasūr | innocent | adj | m |  | hindi-first |
| **बेचना** | becanā | sell | verb |  |  | forward |
| **बेचैनी** | becainī | restlessness | noun | f | बेचैनियाँ | hindi-first |
| **बेटा** | beṭā | son | noun | m | बेटे | forward |
| **बेटी** | beṭī | daughter | noun | f | बेटियाँ | forward |
| **बेतुका** | betukā | absurd, pointless | adj | m |  | hindi-first |
| **बेबसी** | bebasī | helplessness | noun | f | बेबसी | hindi-first |
| **बेमिसाल** | bemisāl | unmatched | adj | m |  | hindi-first |
| **बैंक** | baiṃk | bank | noun | m | बैंक | forward |
| **बैंगनी** | baiṃganī | purple | adj |  |  | forward |
| **बैठना** | baiṭhanā | sit | verb |  |  | forward |
| **बोतल** | botal | bottle | noun | f | बोतलें | forward |
| **बोलना** | bolanā | speak | verb |  |  | forward |
| **भगवान** | bhagavān | god | noun | m | भगवान | forward |
| **भरा** | bharā | full | adj |  |  | forward |
| **भरोसा** | bharosā | trust | noun | m | भरोसा | hindi-first |
| **भाई** | bhāī | brother | noun | m | भाई | forward |
| **भारत** | bhārat | india | noun | m | भारत | forward |
| **भारतीय** | bhāratīy | Indian | adj |  |  | forward |
| **भारी** | bhārī | heavy | adj |  |  | forward |
| **भाषा** | bhāṣā | language | noun | f | भाषाएँ | forward |
| **भाषांतर** | bhāṣāṃtar | translation (between languages) | noun | m | भाषांतर | hindi-first |
| **भी** | bhī | also | adv |  |  | forward |
| **भूखा** | bhūkhā | hungry | adj |  |  | forward |
| **भूरा** | bhūrā | brown | adj |  |  | forward |
| **भूलना** | bhūlanā | forget | verb |  |  | forward |
| **भेजना** | bhejanā | send | verb |  |  | forward |
| **भोजन** | bhojan | meal | noun | m | भोजन | forward |
| **मंदिर** | mṃdir | temple | noun | m | मंदिर | forward |
| **मक्खन** | makkhan | butter | noun | m | मक्खन | forward |
| **मछली** | machalī | fish | noun | f | मछलियाँ | forward |
| **मज़दूर** | mazadūr | worker | noun | m | मज़दूर | forward |
| **मज़बूत** | mazabūt | strong | adj |  |  | forward |
| **मदद** | madad | help | noun | f | मदद | forward |
| **मदद करना** | madad karanā | help | verb |  |  | forward |
| **मन** | man | mind | noun | m | मन | forward |
| **मरना** | maranā | die | verb |  |  | forward |
| **मर्यादा** | maryādā | dignity, limit of propriety | noun | f | मर्यादाएँ | hindi-first |
| **मशहूर** | maśahūr | famous | adj | m |  | hindi-first |
| **मसाला** | masālā | spice | noun | m | मसाले | forward |
| **मस्जिद** | masjid | mosque | noun | f | मस्जिदें | forward |
| **महीना** | mahīnā | month | noun | m | महीने | forward |
| **माँ** | mām̐ | mother | noun | f | माँएँ | forward |
| **मांस** | māṃs | meat | noun | m | मांस | forward |
| **मातृभाषा** | mātr̥bhāṣā | mother tongue | noun | f | मातृभाषाएँ | forward |
| **मानना** | mānanā | believe | verb |  |  | forward |
| **मारना** | māranā | kill | verb |  |  | forward |
| **मिट्टी** | miṭṭī | soil | noun | f | मिट्टी | forward |
| **मिठाई** | miṭhāī | sweet | noun | f | मिठाइयाँ | forward |
| **मिनट** | minaṭ | minute | noun | m | मिनट | forward |
| **मिलना** | milanā | meet | verb |  |  | forward |
| **मीठा** | mīṭhā | sweet | adj |  |  | forward |
| **मुँह** | mum̐h | mouth | noun | m | मुँह | forward |
| **मुख्य** | mukhya | main | adj |  |  | forward |
| **मुड़ना** | muṛanā | turn | verb |  |  | forward |
| **मुश्किल** | muśkil | difficult | adj |  |  | forward |
| **मुस्कान** | muskān | smile | noun | f | मुस्कानें | forward |
| **मुस्कुराना** | muskurānā | smile | verb |  |  | forward |
| **मुहावरा** | muhāvarā | idiom | noun | m | मुहावरे | hindi-first |
| **मृत्यु** | mr̥tyu | death | noun | f | मृत्यु | forward |
| **मेज़** | mez | table | noun | f | मेज़ें | forward |
| **मेहमान** | mehamān | guest | noun | m | मेहमान | forward |
| **मोटा** | moṭā | fat | adj |  |  | forward |
| **मौक़ा** | mauqā | chance | noun | m | मौक़े | forward |
| **मौसम** | mausam | season | noun | m | मौसम | forward |
| **यहाँ** | yahām̐ | here | adv |  |  | forward |
| **या** | yā | or | conj |  |  | forward |
| **यात्रा करना** | yātrā karanā | travel | verb |  |  | forward |
| **याद करना** | yād karanā | remember | verb |  |  | forward |
| **युद्ध** | yuddha | war | noun | m | युद्ध | forward |
| **योजना** | yojanā | plan | noun | f | योजनाएँ | forward |
| **योजना बनाना** | yojanā banānā | plan | verb |  |  | forward |
| **रंग** | rṃg | colour | noun | m | रंग | forward |
| **रखना** | rakhanā | have | verb |  |  | forward |
| **रखना** | rakhanā | keep | verb |  |  | forward |
| **रखना** | rakhanā | put | verb |  |  | forward |
| **रवैया** | ravaiyā | attitude | noun | m | रवैए | hindi-first |
| **रसोइया** | rasoiyā | cook | noun | m | रसोइये | forward |
| **रसोई** | rasoī | kitchen | noun | f | रसोइयाँ | forward |
| **रहना** | rahanā | live | verb |  |  | forward |
| **राजा** | rājā | king | noun | m | राजा | forward |
| **राज्य** | rājya | state | noun | m | राज्य | forward |
| **रात** | rāt | night | noun | f | रातें | forward |
| **रानी** | rānī | queen | noun | f | रानियाँ | forward |
| **रिवाज** | rivāj | custom | noun | m | रिवाज | hindi-first |
| **रुकना** | rukanā | stop | verb |  |  | forward |
| **रूपक** | rūpak | metaphor | noun | m | रूपक | hindi-first |
| **रेत** | ret | sand | noun | f | रेत | forward |
| **रेस्तराँ** | restarām̐ | restaurant | noun | m | रेस्तराँ | forward |
| **रोटी** | roṭī | bread | noun | f | रोटियाँ | forward |
| **रोना** | ronā | cry | verb |  |  | forward |
| **रोशनी** | rośanī | light | noun | f | रोशनी | forward |
| **लंबा** | lṃbā | long | adj |  |  | forward |
| **लंबा** | lṃbā | tall | adj |  |  | forward |
| **लक्षण** | lakṣaṇ | symptom, characteristic | noun | m | लक्षण | hindi-first |
| **लक्षणा** | lakṣaṇā | figurative meaning | noun | f | लक्षणाएँ | hindi-first |
| **लगभग** | lagabhag | almost | adv |  |  | forward |
| **लड़का** | laṛakā | boy | noun | m | लड़के | forward |
| **लड़की** | laṛakī | girl | noun | f | लड़कियाँ | forward |
| **लाख** | lākh | million | num |  |  | forward |
| **लाना** | lānā | bring | verb |  |  | forward |
| **लाल** | lāl | red | adj |  |  | forward |
| **लिखना** | likhanā | write | verb |  |  | forward |
| **लिपि** | lipi | script | noun | f | लिपियाँ | hindi-first |
| **लिपिक** | lipik | clerk | noun | m | लिपिक | forward |
| **लिहाज़** | lihāz | consideration, regard | noun | m | लिहाज़ | hindi-first |
| **ले जाना** | le jānā | carry | verb |  |  | forward |
| **लेकिन** | lekin | but | conj |  |  | forward |
| **लेखक** | lekhak | writer | noun | m | लेखक | forward |
| **लेना** | lenā | take | verb |  |  | forward |
| **लोकप्रिय** | lokapriy | popular | adj |  |  | forward |
| **लोकोक्ति** | lokokti | folk proverb | noun | f | लोकोक्तियाँ | hindi-first |
| **लोग** | log | people | noun | m | लोग | forward |
| **लौटना** | lauṭanā | return | verb |  |  | forward |
| **वर्तनी** | vartanī | spelling | noun | f | वर्तनियाँ | hindi-first |
| **वहाँ** | vahām̐ | there | adv |  |  | forward |
| **वाक्य** | vākya | sentence | noun | m | वाक्य | hindi-first |
| **वादा** | vādā | promise | noun | m | वादे | forward |
| **वादा करना** | vādā karanā | promise | verb |  |  | forward |
| **विचार** | vicār | idea | noun | m | विचार | forward |
| **विज्ञान** | vijñān | science | noun | m | विज्ञान | forward |
| **विलोम** | vilom | antonym | noun | m | विलोम | hindi-first |
| **विश्वविद्यालय** | viśvavidyālay | university | noun | m | विश्वविद्यालय | forward |
| **वैज्ञानिक** | vaijñānik | scientist | noun | m | वैज्ञानिक | forward |
| **व्यंजना** | vyaṃjanā | suggestion, implied meaning | noun | f | व्यंजनाएँ | hindi-first |
| **व्यक्ति** | vyakti | person | noun | m | व्यक्ति | forward |
| **व्यर्थ** | vyartha | useless, in vain | adj | m |  | hindi-first |
| **व्यस्त** | vyasta | busy | adj |  |  | forward |
| **व्याकरण** | vyākaraṇ | grammar | noun | m | व्याकरण | hindi-first |
| **व्यापार** | vyāpār | business | noun | m | व्यापार | forward |
| **व्युत्पत्ति** | vyutpatti | etymology | noun | f | व्युत्पत्तियाँ | hindi-first |
| **शगुन** | śagun | omen, auspicious sign | noun | m | शगुन | hindi-first |
| **शब्द** | śabda | word | noun | m | शब्द | forward |
| **शब्दकोश** | śabdakoś | dictionary | noun | m | शब्दकोश | hindi-first |
| **शरीर** | śarīr | body | noun | m | शरीर | forward |
| **शहद** | śahad | honey | noun | m | शहद | forward |
| **शहर** | śahar | city | noun | m | शहर | forward |
| **शांत** | śāṃt | quiet | adj |  |  | forward |
| **शांति** | śāṃti | peace | noun | f | शांति | forward |
| **शादी** | śādī | marriage | noun | f | शादियाँ | forward |
| **शाम** | śām | evening | noun | f | शामें | forward |
| **शायद** | śāyad | maybe | adv |  |  | forward |
| **शिकायत** | śikāyat | complaint | noun | f | शिकायतें | hindi-first |
| **शिक्षक** | śikṣak | teacher | noun | m | शिक्षक | forward |
| **शिक्षा** | śikṣā | education | noun | f | शिक्षा | forward |
| **शिशु** | śiśu | baby | noun | m | शिशु | forward |
| **शुक्रिया** | śukriyā | thanks | interj | m |  | hindi-first |
| **शुरुआत** | śuruāt | beginning | noun | f | शुरुआतें | forward |
| **शुरू करना** | śurū karanā | start | verb |  |  | forward |
| **शुरू करना** | śurū karanā | begin | verb |  |  | forward |
| **शून्य** | śūnya | 0 | num |  |  | forward |
| **शेर** | śer | lion | noun | m | शेर | forward |
| **संकोच** | sṃkoc | hesitation | noun | m | संकोच | hindi-first |
| **संख्या** | sṃkhyā | number | noun | f | संख्याएँ | forward |
| **संगीत** | sṃgīt | music | noun | m | संगीत | forward |
| **संग्रहालय** | sṃgrahālay | museum | noun | m | संग्रहालय | forward |
| **संतरा** | sṃtarā | orange | noun | m | संतरे | forward |
| **संदर्भ** | sṃdarbha | context, reference | noun | m | संदर्भ | hindi-first |
| **संदेश** | sṃdeś | message | noun | m | संदेश | forward |
| **संभव** | sṃbhav | possible | adj |  |  | forward |
| **संस्कार** | sṃskār | values, upbringing | noun | m | संस्कार | hindi-first |
| **संस्कृति** | sṃskr̥ti | culture | noun | f | संस्कृतियाँ | forward |
| **सच** | sac | truth | noun | m | सच | forward |
| **सचमुच** | sacamuc | really | adv |  |  | forward |
| **सच्चा** | saccā | true | adj |  |  | forward |
| **सड़क** | saṛak | road | noun | f | सड़कें | forward |
| **सत्तर** | sattar | 70 | num |  |  | forward |
| **सत्रह** | satrah | 17 | num |  |  | forward |
| **सपना** | sapanā | dream | noun | m | सपने | forward |
| **सफलता** | saphalatā | success | noun | f | सफलताएँ | forward |
| **सफ़ेद** | safed | white | adj |  |  | forward |
| **सब्ज़ी** | sabzī | vegetable | noun | f | सब्ज़ियाँ | forward |
| **समझना** | samajhanā | understand | verb |  |  | forward |
| **समय** | samay | time | noun | m | समय | forward |
| **समस्या** | samasyā | problem | noun | f | समस्याएँ | forward |
| **समानार्थी** | samānārthī | synonym | noun | m | समानार्थी | hindi-first |
| **समुद्र** | samudra | sea | noun | m | समुद्र | forward |
| **सरकार** | sarakār | government | noun | f | सरकारें | forward |
| **सराहनीय** | sarāhanīy | praiseworthy | adj | m |  | hindi-first |
| **सर्दी** | sardī | winter | noun | f | सर्दी | forward |
| **सवाल** | savāl | question | noun | m | सवाल | forward |
| **सही** | sahī | right | adj |  |  | forward |
| **साँप** | sām̐p | snake | noun | m | साँप | forward |
| **साइकिल** | sāikil | bicycle | noun | f | साइकिलें | forward |
| **साठ** | sāṭh | 60 | num |  |  | forward |
| **सात** | sāt | 7 | num |  |  | forward |
| **सात** | sāt | seven | num |  |  | forward |
| **साथ** | sāth | together | adv |  |  | forward |
| **सादा** | sādā | simple | adj |  |  | forward |
| **साफ़** | sāf | clean | adj |  |  | forward |
| **साफ़ करना** | sāf karanā | clean | verb |  |  | forward |
| **सार्थक** | sārthak | meaningful | adj | m |  | hindi-first |
| **साल** | sāl | year | noun | m | साल | forward |
| **सावधान** | sāvadhān | careful | adj |  |  | forward |
| **सिक्का** | sikkā | coin | noun | m | सिक्के | forward |
| **सिर** | sir | head | noun | m | सिर | forward |
| **सिर्फ़** | sirf | only | adv |  |  | forward |
| **सीखना** | sīkhanā | learn | verb |  |  | forward |
| **सुंदर** | suṃdar | beautiful | adj |  |  | forward |
| **सुनना** | sunanā | listen | verb |  |  | forward |
| **सुनना** | sunanā | hear | verb |  |  | forward |
| **सुबह** | subah | morning | noun | f | सुबहें | forward |
| **सुरक्षित** | surakṣit | safe | adj |  |  | forward |
| **सूखा** | sūkhā | dry | adj |  |  | forward |
| **सूरज** | sūraj | sun | noun | m | सूरज | forward |
| **सेब** | seb | apple | noun | m | सेब | forward |
| **सैनिक** | sainik | soldier | noun | m | सैनिक | forward |
| **सोच** | soc | thinking, outlook | noun | f | सोच | hindi-first |
| **सोचना** | socanā | think | verb |  |  | forward |
| **सोना** | sonā | sleep | verb |  |  | forward |
| **सोलह** | solah | 16 | num |  |  | forward |
| **सौ** | sau | 100 | num |  |  | forward |
| **सौ** | sau | hundred | num |  |  | forward |
| **स्कूल** | skūl | school | noun | m | स्कूल | forward |
| **स्टेशन** | sṭeśan | station | noun | m | स्टेशन | forward |
| **स्नेह** | sneh | affection | noun | m | स्नेह | hindi-first |
| **स्लेटी** | sleṭī | grey | adj |  |  | forward |
| **स्वस्थ** | svastha | healthy | adj |  |  | forward |
| **स्वास्थ्य** | svāsthya | health | noun | m | स्वास्थ्य | forward |
| **हँसना** | hm̐sanā | laugh | verb |  |  | forward |
| **हज़ार** | hazār | 1000 | num |  |  | forward |
| **हज़ार** | hazār | thousand | num |  |  | forward |
| **हफ़्ता** | haftā | week | noun | m | हफ़्ते | forward |
| **हमेशा** | hameśā | always | adv |  |  | forward |
| **हरा** | harā | green | adj |  |  | forward |
| **हलचल** | halacal | commotion | noun | f | हलचल | hindi-first |
| **हल्का** | halkā | light | adj |  |  | forward |
| **हवा** | havā | air | noun | f | हवा | forward |
| **हवा** | havā | wind | noun | f | हवाएँ | forward |
| **हवाई अड्डा** | havāī aḍḍā | airport | noun | m | हवाई अड्डे | forward |
| **हाँ** | hām̐ | yes | adv |  |  | forward |
| **हाथ** | hāth | hand | noun | m | हाथ | forward |
| **हाथी** | hāthī | elephant | noun | m | हाथी | forward |
| **हालाँकि** | hālām̐ki | although | conj |  |  | forward |
| **हास्यास्पद** | hāsyāspad | ridiculous | adj | m |  | hindi-first |
| **हिन्दी** | hindī | Hindi | adj |  |  | forward |
| **हिम्मत** | himmat | courage | noun | f | हिम्मत | hindi-first |
| **हिलना** | hilanā | move | verb |  |  | forward |
| **हिस्सा** | hissā | part | noun | m | हिस्से | forward |
| **होटल** | hoṭal | hotel | noun | m | होटल | forward |
| **होना** | honā | be | verb |  |  | forward |
| **हौसला** | hausalā | spirit, morale | noun | m | हौसले | hindi-first |

---

## Part 4 · Names

### Places

| English | हिन्दी |
|---|---|
| ahmedabad | **अहमदाबाद** |
| america | **अमेरिका** |
| australia | **ऑस्ट्रेलिया** |
| bangalore | **बेंगलुरु** |
| bengal | **बंगाल** |
| bengaluru | **बेंगलुरु** |
| bhopal | **भोपाल** |
| bihar | **बिहार** |
| chandigarh | **चंडीगढ़** |
| chennai | **चेन्नई** |
| china | **चीन** |
| delhi | **दिल्ली** |
| dubai | **दुबई** |
| england | **इंग्लैंड** |
| france | **फ़्रांस** |
| ganga | **गंगा** |
| germany | **जर्मनी** |
| goa | **गोवा** |
| gujarat | **गुजरात** |
| himalaya | **हिमालय** |
| hyderabad | **हैदराबाद** |
| india | **भारत** |
| jaipur | **जयपुर** |
| japan | **जापान** |
| kanpur | **कानपुर** |
| kerala | **केरल** |
| kolkata | **कोलकाता** |
| london | **लंदन** |
| lucknow | **लखनऊ** |
| maharashtra | **महाराष्ट्र** |
| mumbai | **मुंबई** |
| nagpur | **नागपुर** |
| nepal | **नेपाल** |
| new delhi | **नई दिल्ली** |
| odisha | **ओडिशा** |
| pakistan | **पाकिस्तान** |
| paris | **पेरिस** |
| patna | **पटना** |
| pune | **पुणे** |
| punjab | **पंजाब** |
| rajasthan | **राजस्थान** |
| russia | **रूस** |
| singapore | **सिंगापुर** |
| surat | **सूरत** |
| taj mahal | **ताज महल** |
| tamil nadu | **तमिलनाडु** |
| tokyo | **टोक्यो** |
| uttar pradesh | **उत्तर प्रदेश** |
| varanasi | **वाराणसी** |
| yamuna | **यमुना** |

### People

| English | हिन्दी |
|---|---|
| ambedkar | **अंबेडकर** |
| amit | **अमित** |
| anjali | **अंजलि** |
| arjun | **अर्जुन** |
| bhola | **भोला** |
| buddha | **बुद्ध** |
| deepak | **दीपक** |
| gandhi | **गांधी** |
| ganesh | **गणेश** |
| kiran | **किरण** |
| krishna | **कृष्ण** |
| lakshmi | **लक्ष्मी** |
| meera | **मीरा** |
| neha | **नेहा** |
| nehru | **नेहरू** |
| pooja | **पूजा** |
| priya | **प्रिया** |
| rahul | **राहुल** |
| ram | **राम** |
| ravi | **रवि** |
| shiva | **शिव** |
| sita | **सीता** |
| sunita | **सुनीता** |
| tagore | **टैगोर** |
| vikram | **विक्रम** |

### Languages

| English | हिन्दी |
|---|---|
| assamese | **असमिया** |
| bengali | **बंगाली** |
| bhojpuri | **भोजपुरी** |
| english | **अंग्रेज़ी** |
| gujarati | **गुजराती** |
| hindi | **हिन्दी** |
| kannada | **कन्नड़** |
| malayalam | **मलयालम** |
| marathi | **मराठी** |
| odia | **ओड़िया** |
| punjabi | **पंजाबी** |
| sanskrit | **संस्कृत** |
| tamil | **तमिल** |
| telugu | **तेलुगु** |
| urdu | **उर्दू** |

### Festivals

| English | हिन्दी |
|---|---|
| baisakhi | **बैसाखी** |
| bihu | **बिहू** |
| chhath | **छठ** |
| christmas | **क्रिसमस** |
| diwali | **दिवाली** |
| durga puja | **दुर्गा पूजा** |
| dussehra | **दशहरा** |
| eid | **ईद** |
| gandhi jayanti | **गांधी जयंती** |
| ganesh chaturthi | **गणेश चतुर्थी** |
| holi | **होली** |
| independence day | **स्वतंत्रता दिवस** |
| janmashtami | **जन्माष्टमी** |
| lohri | **लोहड़ी** |
| mahashivratri | **महाशिवरात्रि** |
| makar sankranti | **मकर संक्रांति** |
| navratri | **नवरात्रि** |
| new year | **नया साल** |
| onam | **ओणम** |
| pongal | **पोंगल** |
| raksha bandhan | **रक्षा बंधन** |
| ram navami | **राम नवमी** |
| republic day | **गणतंत्र दिवस** |
| ugadi | **उगादी** |

### Months

| English | हिन्दी |
|---|---|
| april | **अप्रैल** |
| august | **अगस्त** |
| december | **दिसंबर** |
| february | **फ़रवरी** |
| january | **जनवरी** |
| july | **जुलाई** |
| june | **जून** |
| march | **मार्च** |
| may | **मई** |
| november | **नवंबर** |
| october | **अक्टूबर** |
| september | **सितंबर** |

### Days

| English | हिन्दी |
|---|---|
| friday | **शुक्रवार** |
| monday | **सोमवार** |
| saturday | **शनिवार** |
| sunday | **रविवार** |
| thursday | **गुरुवार** |
| tuesday | **मंगलवार** |
| wednesday | **बुधवार** |

### Directions

| English | हिन्दी |
|---|---|
| east | **पूर्व** |
| north | **उत्तर** |
| northeast | **पूर्वोत्तर** |
| northwest | **पश्चिमोत्तर** |
| south | **दक्षिण** |
| southeast | **दक्षिण-पूर्व** |
| southwest | **दक्षिण-पश्चिम** |
| west | **पश्चिम** |

### Institutions

| English | हिन्दी |
|---|---|
| aadhaar | **आधार** |
| election commission | **चुनाव आयोग** |
| municipal corporation | **नगर निगम** |
| paisa | **पैसा** |
| pan card | **पैन कार्ड** |
| parliament | **संसद** |
| police station | **थाना** |
| post office | **डाकघर** |
| railway | **रेलवे** |
| reserve bank of india | **भारतीय रिज़र्व बैंक** |
| rupee | **रुपया** |
| supreme court | **सर्वोच्च न्यायालय** |

### Texts

| English | हिन्दी |
|---|---|
| bhagavad gita | **भगवद्गीता** |
| gita | **गीता** |
| mahabharata | **महाभारत** |
| puranas | **पुराण** |
| ramayana | **रामायण** |
| rigveda | **ऋग्वेद** |
| upanishads | **उपनिषद** |
| vedas | **वेद** |

---

## Part 5 · Phrases

| English | हिन्दी | Register | Gloss |
|---|---|---|---|
| thank you | **धन्यवाद** | polite | thanks |
| thanks | **शुक्रिया** | neutral | thanks |
| good morning | **सुप्रभात** | polite | morning greeting |
| good evening | **शुभ संध्या** | polite | evening greeting |
| good night | **शुभ रात्रि** | polite | night farewell |
| how are you | **आप कैसे हैं?** | polite | how are you |
| i am fine | **मैं ठीक हूँ।** | neutral | I am well |
| what is your name | **आपका नाम क्या है?** | polite | name question |
| my name is | **मेरा नाम** | neutral | name statement — needs a name after it |
| nice to meet you | **आपसे मिलकर ख़ुशी हुई।** | polite | pleased to meet you |
| see you later | **फिर मिलेंगे।** | neutral | see you |
| goodbye | **अलविदा** | neutral | farewell |
| excuse me | **माफ़ कीजिए** | polite | excuse me |
| sorry | **क्षमा करें** | polite | apology |
| no problem | **कोई बात नहीं।** | neutral | no problem |
| welcome | **स्वागत है** | polite | welcome |
| how much is this | **यह कितने का है?** | neutral | price question |
| where is the toilet | **शौचालय कहाँ है?** | polite | directions |
| i do not know | **मुझे नहीं पता।** | neutral | I don't know |
| i do not understand | **मैं समझा नहीं।** | neutral | I don't understand |
| please speak slowly | **कृपया धीरे बोलिए।** | polite | request |
| please sit down | **कृपया बैठिए।** | polite | invitation |
| what is this | **यह क्या है?** | neutral | identification |
| how old are you | **आपकी उम्र क्या है?** | polite | age question |
| i love you | **मैं तुमसे प्यार करता हूँ।** | intimate | declaration — masculine speaker |
| happy birthday | **जन्मदिन की शुभकामनाएँ।** | polite | birthday wish |
| all the best | **शुभकामनाएँ।** | polite | good wishes |
| take care | **अपना ख़्याल रखिए।** | polite | farewell |
| long time no see | **बहुत दिनों बाद मिले।** | neutral | greeting after a gap |
| what happened | **क्या हुआ?** | neutral | enquiry |
| let us go | **चलिए चलें।** | polite | suggestion |
| i am hungry | **मुझे भूख लगी है।** | neutral | hunger |
| i am thirsty | **मुझे प्यास लगी है।** | neutral | thirst |
| it is raining | **बारिश हो रही है।** | neutral | weather |
| one moment please | **एक मिनट रुकिए।** | polite | wait |

---

## Part 6 · Idioms — मुहावरे और लोकोक्तियाँ

Each entry has four levels: **शब्दार्थ** (word for word), **अर्थ** (what it means), the English idiom that does the same work, and **अनर्थ** — the wrong meaning a literal translation produces.

### नौ दो ग्यारह होना

*nau do gyārah honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to become nine and eleven |
| अर्थ (meaning) | to run away, to vanish |
| English | to take to one's heels |
| उदाहरण | पुलिस को देखते ही चोर नौ दो ग्यारह हो गया। |
| In English | The moment he saw the police, the thief ran off. |
| **अनर्थ** | It is not arithmetic and not a sum: 'nine and eleven' adds to nothing. A literal translation gives a sentence about numbers. |

### आँख का तारा

*āṃkh kā tārā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | the star of the eye |
| अर्थ (meaning) | someone extremely dear |
| English | the apple of one's eye |
| उदाहरण | वह अपने पिता की आँख का तारा है। |
| In English | He is the apple of his father's eye. |
| **अनर्थ** | Not an eye condition and not a star; the literal reading describes anatomy or astronomy. |

### आँखों में धूल झोंकना

*āṃkhoṃ meṃ dhūl jhoṃkanā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to throw dust into the eyes |
| अर्थ (meaning) | to deceive cleverly |
| English | to pull the wool over someone's eyes |
| उदाहरण | दुकानदार ने ग्राहक की आँखों में धूल झोंक दी। |
| In English | The shopkeeper pulled the wool over the customer's eyes. |
| **अनर्थ** | No dust and no eyes are involved; it describes deception, not an assault. |

### अंधे की लाठी

*andhe kī lāṭhī* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | the blind man's stick |
| अर्थ (meaning) | someone's only support |
| English | a person's sole support |
| उदाहरण | बुढ़ापे में बेटा ही उसकी अंधे की लाठी है। |
| In English | In old age his son is his only support. |
| **अनर्थ** | It does not describe a blind person's belongings; it describes who supports whom. |

### अपने पैरों पर खड़ा होना

*apne pairõ par khaṛā honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to stand on one's own feet |
| अर्थ (meaning) | to be self-reliant |
| English | to stand on one's own two feet |
| उदाहरण | पढ़ाई के बाद वह अपने पैरों पर खड़ा हो गया। |
| In English | After his studies he stood on his own two feet. |
| **अनर्थ** | Not about posture or standing; it means financial and personal independence. |

### आग बबूला होना

*āg babūlā honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to become fire and babool |
| अर्थ (meaning) | to be furious |
| English | to be hopping mad |
| उदाहरण | नतीजा सुनकर वह आग बबूला हो गया। |
| In English | Hearing the result he was hopping mad. |
| **अनर्थ** | Neither fire nor the babool tree appears in the meaning; only anger does. |

### आसमान सिर पर उठाना

*āsmān sir par uṭhānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to lift the sky onto one's head |
| अर्थ (meaning) | to raise a huge uproar |
| English | to kick up a row |
| उदाहरण | एक छोटी बात पर उसने आसमान सिर पर उठा लिया। |
| In English | Over a small thing he kicked up a huge row. |
| **अनर्थ** | Nobody lifts the sky; the phrase is about noise and protest. |

### ईद का चाँद होना

*īd kā cāṃd honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to be the moon of Eid |
| अर्थ (meaning) | to be rarely seen |
| English | to be a rare sight |
| उदाहरण | वह आजकल ईद का चाँद हो गया है। |
| In English | These days he is a rare sight. |
| **अनर्थ** | It is not praise of beauty. The Eid moon is looked for once a year, so the phrase means someone who hardly turns up. |

### उल्टी गंगा बहाना

*ulṭī gaṃgā bahānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to make the Ganga flow backwards |
| अर्थ (meaning) | to act against the natural order |
| English | to swim against the tide |
| उदाहरण | पुरानी रीतों के ख़िलाफ़ जाना उल्टी गंगा बहाना है। |
| In English | Going against old customs is swimming against the tide. |
| **अनर्थ** | It is not about a river or irrigation; it is about reversing what is expected. |

### एक और एक ग्यारह होना

*ek aur ek gyārah honā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | one and one becoming eleven |
| अर्थ (meaning) | unity multiplies strength |
| English | united we stand, divided we fall |
| उदाहरण | मिलकर काम करो, एक और एक ग्यारह होते हैं। |
| In English | Work together — unity is strength. |
| **अनर्थ** | Arithmetically it is false, and that is the point: the phrase is not a sum but a claim about cooperation. |

### कान भरना

*kān bharnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to fill the ear |
| अर्थ (meaning) | to tell tales, to poison someone's mind |
| English | to whisper in someone's ear |
| उदाहरण | उसने मालिक के कान भर दिए। |
| In English | He whispered poison into the boss's ear. |
| **अनर्थ** | Nothing is poured into an ear; the phrase is about slander. |

### कान खड़े होना

*kān khaṛe honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for the ears to stand up |
| अर्थ (meaning) | to become alert |
| English | to prick up one's ears |
| उदाहरण | ख़बर सुनते ही उसके कान खड़े हो गए। |
| In English | At the news he pricked up his ears. |
| **अनर्थ** | Not a medical symptom; it means attention, not anatomy. |

### कमर कसना

*kamar kasnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to tighten the waist |
| अर्थ (meaning) | to prepare for action |
| English | to gird up one's loins |
| उदाहरण | चुनाव लड़ने के लिए उसने कमर कस ली। |
| In English | He girded himself to fight the election. |
| **अनर्थ** | Not about clothing or weight; it is readiness, not a belt. |

### कलई खुलना

*kalaī khulnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for the tin coating to come off |
| अर्थ (meaning) | true colours revealed |
| English | to show one's true colours |
| उदाहरण | थोड़ी देर में उसकी कलई खुल गई। |
| In English | Within minutes he showed his true colours. |
| **अनर्थ** | It is not metalwork. कलई is the coating on a vessel; losing it exposes the base metal — that is the image, and the meaning is a person's real nature. |

### कलेजा मुँह में आना

*kalejā muṃh meṃ ānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for the liver to come into the mouth |
| अर्थ (meaning) | to be terrified |
| English | one's heart in one's mouth |
| उदाहरण | अचानक आवाज़ सुनकर उसका कलेजा मुँह में आ गया। |
| In English | At the sudden noise his heart came into his mouth. |
| **अनर्थ** | Nothing moves inside the body; the phrase reports fear, not a symptom. |

### काटो तो खून नहीं

*kāṭo to khūn nahīṃ* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | cut me and there is no blood |
| अर्थ (meaning) | utterly drained, stunned or penniless |
| English | drained dry |
| उदाहरण | इतनी गर्मी में काटो तो खून नहीं। |
| In English | In this heat one is drained dry. |
| **अनर्थ** | It is not an injury and not a threat; it describes exhaustion or shock. |

### खून का प्यासा

*khūn kā pyāsā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | thirsty for blood |
| अर्थ (meaning) | murderous, vengeful |
| English | bloodthirsty |
| उदाहरण | वह अपने दुश्मन का खून का प्यासा है। |
| In English | He is bloodthirsty where his enemy is concerned. |
| **अनर्थ** | It is not literal thirst, and in ordinary speech it means deep enmity, not cannibalism. |

### गागर में सागर भरना

*gāgar meṃ sāgar bharnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to fill the ocean into a pitcher |
| अर्थ (meaning) | to say a great deal in very few words |
| English | to pack an ocean into a jar |
| उदाहरण | उसकी कविता गागर में सागर भरती है। |
| In English | His poem packs an ocean into a jar. |
| **अनर्थ** | Not about water or vessels; it is a claim about compression of meaning. |

### गुड़ गोबर करना

*guṛ gobar karnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to turn jaggery into dung |
| अर्थ (meaning) | to spoil something good |
| English | to make a mess of it |
| उदाहरण | अच्छा मौक़ा था, उसने गुड़ गोबर कर दिया। |
| In English | It was a good chance; he made a mess of it. |
| **अनर्थ** | Nothing sweet or agricultural is involved; it means ruining what was working. |

### चार चाँद लगाना

*cār cāṃd lagānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to attach four moons |
| अर्थ (meaning) | to add glory or charm |
| English | to add lustre |
| उदाहरण | मेहमानों के आने से शादी में चार चाँद लग गए। |
| In English | The guests' arrival added lustre to the wedding. |
| **अनर्थ** | Not astronomy and not four of anything; it means enhancement. |

### छक्के छुड़ाना

*chakke chuṛānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to knock the sixes loose |
| अर्थ (meaning) | to defeat thoroughly |
| English | to thrash |
| उदाहरण | भारतीय टीम ने विरोधी टीम के छक्के छुड़ा दिए। |
| In English | The Indian team thrashed the opposition. |
| **अनर्थ** | It sounds like cricket but is not about scoring sixes; it is about a crushing defeat. |

### जलती आग में घी डालना

*jaltī āg meṃ ghī ḍālnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to pour ghee on a burning fire |
| अर्थ (meaning) | to make a bad situation worse |
| English | to add fuel to the fire |
| उदाहरण | उसकी बातों ने जलती आग में घी डाल दिया। |
| In English | His words added fuel to the fire. |
| **अनर्थ** | Not cooking; the phrase is about escalation. |

### जी का जंजाल

*jī kā jaṃjāl* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | a tangle of the heart |
| अर्थ (meaning) | a nuisance, an unwanted burden |
| English | a pain in the neck |
| उदाहरण | यह पुरानी गाड़ी जी का जंजाल है। |
| In English | This old car is a pain in the neck. |
| **अनर्थ** | Not affection and not love; जी here is the self, and the phrase is a complaint. |

### डंके की चोट पर

*ḍaṃke kī coṭ par* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | on the beat of the drum |
| अर्थ (meaning) | openly, without shame |
| English | openly, brazenly |
| उदाहरण | वह डंके की चोट पर झूठ बोलता है। |
| In English | He lies openly, without a trace of shame. |
| **अनर्थ** | Not music or a festival; the drum is the image of public announcement. |

### ताक में रहना

*tāk meṃ rahnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to stay at the eaves |
| अर्थ (meaning) | to lie in wait, to be on the lookout |
| English | to be on the lookout |
| उदाहरण | वह मौक़े की ताक में रहता है। |
| In English | He is always on the lookout for an opportunity. |
| **अनर्थ** | Not architecture; it means watchfulness, sometimes with bad intent. |

### दाँत खट्टे करना

*dāṃt khaṭṭe karnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to make the teeth sour |
| अर्थ (meaning) | to defeat badly |
| English | to give someone a thrashing |
| उदाहरण | मुक़ाबले में उसने सबके दाँत खट्टे कर दिए। |
| In English | In the contest he thrashed everyone. |
| **अनर्थ** | Not about taste or dentistry; it reports defeat. |

### दाल में काला होना

*dāl meṃ kālā honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for there to be something black in the lentils |
| अर्थ (meaning) | something is suspicious here |
| English | there is a catch somewhere |
| उदाहरण | इस सौदे में कुछ दाल में काला है। |
| In English | There is a catch in this deal. |
| **अनर्थ** | Not food inspection; it means a hidden problem. |

### दिन दूनी रात चौगुनी

*din dūnī rāt cauguṇī* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | days doubled, nights quadrupled |
| अर्थ (meaning) | very rapid progress |
| English | by leaps and bounds |
| उदाहरण | उसका कारोबार दिन दूनी रात चौगुनी बढ़ रहा है। |
| In English | His business is growing by leaps and bounds. |
| **अनर्थ** | Not a calendar and not a rate of interest; it means speed of growth. |

### दुम दबाकर भागना

*dum dabākar bhāgnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to run with the tail tucked in |
| अर्थ (meaning) | to flee in fear |
| English | to run with one's tail between one's legs |
| उदाहरण | शोर सुनकर चोर दुम दबाकर भाग गए। |
| In English | Hearing the noise, the thieves ran with their tails between their legs. |
| **अनर्थ** | Humans have no tail; the phrase is about cowardice, not anatomy. |

### धूप में बाल सफ़ेद करना

*dhūp meṃ bāl safed karnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to whiten one's hair in the sun |
| अर्थ (meaning) | to spend a lifetime at something |
| English | to spend a lifetime at it |
| उदाहरण | उसने इस काम में धूप में बाल सफ़ेद कर दिए। |
| In English | He spent a lifetime on this work. |
| **अनर्थ** | Not a hair treatment or ageing as such; it measures long service. |

### नाक में दम करना

*nāk meṃ dam karnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to put one's breath into the nose |
| अर्थ (meaning) | to harass someone thoroughly |
| English | to pester someone to death |
| उदाहरण | बच्चों ने माँ की नाक में दम कर दिया। |
| In English | The children pestered their mother to death. |
| **अनर्थ** | Not a breathing problem; it means exhausting someone with demands. |

### नाक कटना

*nāk kaṭnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for the nose to be cut |
| अर्थ (meaning) | to lose face |
| English | to be disgraced |
| उदाहरण | बेटे के काम से परिवार की नाक कट गई। |
| In English | The family was disgraced by the son's deed. |
| **अनर्थ** | No injury happens; it is reputation, not a wound. |

### नाक रगड़ना

*nāk ragaṛnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to rub the nose |
| अर्थ (meaning) | to plead humbly |
| English | to grovel |
| उदाहरण | उसने बहुत नाक रगड़ी, फिर भी काम नहीं हुआ। |
| In English | He grovelled a great deal, yet nothing came of it. |
| **अनर्थ** | Not hygiene and not an itch; it is humiliation. |

### पानी-पानी होना

*pānī-pānī honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to become water |
| अर्थ (meaning) | to be deeply ashamed |
| English | to be mortified |
| उदाहरण | सबके सामने बेइज़्ज़ती होते ही वह पानी-पानी हो गया। |
| In English | As soon as he was insulted in public he was mortified. |
| **अनर्थ** | Nobody gets wet and nothing melts; the phrase reports shame. |

### पीठ ठोंकना

*pīṭh ṭhoṃknā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to strike the back |
| अर्थ (meaning) | to encourage, to praise |
| English | to pat someone on the back |
| उदाहरण | अध्यापक ने अच्छे काम पर उसकी पीठ ठोंकी। |
| In English | The teacher patted him on the back for good work. |
| **अनर्थ** | It is not a blow; ठोंकना here is the pat of encouragement. |

### पेट में चूहे दौड़ना

*peṭ meṃ cūhe dauṛnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for mice to run in the stomach |
| अर्थ (meaning) | to be very hungry |
| English | to be starving |
| उदाहरण | दोपहर तक कुछ नहीं खाया, पेट में चूहे दौड़ रहे हैं। |
| In English | I have eaten nothing since morning; I am starving. |
| **अनर्थ** | Not a medical condition and not about animals; it is hunger. |

### फूँक-फूँक कर कदम रखना

*phūṃk-phūṃk kar qadam rakhnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to step after blowing on the spot |
| अर्थ (meaning) | to be extremely cautious |
| English | to tread on eggshells |
| उदाहरण | नई नौकरी में वह फूँक-फूँक कर कदम रखता है। |
| In English | In his new job he treads on eggshells. |
| **अनर्थ** | Not about a hot floor; it is caution, often from fear of error. |

### बगल में छोरा, शहर में ढिंढोरा

*bagal meṃ chorā, śahar meṃ ḍhiṃḍhorā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | the boy in one's lap, the drum beaten across town |
| अर्थ (meaning) | searching far for what is right at hand |
| English | missing what is under one's nose |
| उदाहरण | किताब सामने रखी है और तुम ढूँढ़ रहे हो — बगल में छोरा, शहर में ढिंढोरा। |
| In English | The book is right here and you are hunting for it — missing what is under your nose. |
| **अनर्थ** | Not a lost child and not a public announcement; it is about looking in the wrong place. |

### बाल की खाल उतारना

*bāl kī khāl utārnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to skin a hair |
| अर्थ (meaning) | to split hairs, to over-analyse |
| English | to split hairs |
| उदाहरण | इतनी छोटी बात पर बाल की खाल मत उतारो। |
| In English | Do not split hairs over such a small thing. |
| **अनर्थ** | Nothing is skinned; the phrase mocks excessive precision. |

### बोलती बंद होना

*boltī baṃd honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for speech to be shut |
| अर्थ (meaning) | to be silenced |
| English | to be struck dumb |
| उदाहरण | जवाब सुनकर उसकी बोलती बंद हो गई। |
| In English | Hearing the reply he was struck dumb. |
| **अनर्थ** | Not a lost voice; it means an argument ended. |

### भीगी बिल्ली बनना

*bhīgī billī bannā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to become a wet cat |
| अर्थ (meaning) | to look sheepish and subdued |
| English | to look like a drowned rat |
| उदाहरण | डाँट खाकर वह भीगी बिल्ली बन गया। |
| In English | After being scolded he looked like a drowned rat. |
| **अनर्थ** | Not about cats or water; it describes a humbled person. |

### मुँह में पानी आना

*muṃh meṃ pānī ānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for water to come into the mouth |
| अर्थ (meaning) | to crave a food |
| English | to make one's mouth water |
| उदाहरण | मिठाई देखकर मुँह में पानी आ गया। |
| In English | Seeing the sweets made my mouth water. |
| **अनर्थ** | Not drooling and not thirst; it is appetite. |

### राई का पहाड़ बनाना

*rāī kā pahāṛ bannā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to make a mountain of a mustard seed |
| अर्थ (meaning) | to exaggerate a small thing |
| English | to make a mountain out of a molehill |
| उदाहरण | बात को राई का पहाड़ मत बनाओ। |
| In English | Do not make a mountain out of a molehill. |
| **अनर्थ** | Not geology and not size; it is exaggeration. |

### लोहे के चने चबाना

*lohe ke cane cabānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to chew gram made of iron |
| अर्थ (meaning) | to attempt something extremely hard |
| English | to bite off a lot |
| उदाहरण | इस परीक्षा में पास होना लोहे के चने चबाना है। |
| In English | Passing this exam is biting off a lot. |
| **अनर्थ** | Not food; the impossibility of chewing iron carries the meaning. |

### श्रीगणेश करना

*śrīgaṇeś karnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to invoke Ganesha |
| अर्थ (meaning) | to begin a work auspiciously |
| English | to kick off |
| उदाहरण | समारोह की शुरुआत श्रीगणेश से हुई। |
| In English | The function kicked off with an invocation. |
| **अनर्थ** | It is not worship for its own sake; it marks the start of something. |

### सिर पर पैर रखकर भागना

*sir par pair rakhkar bhāgnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to run with feet on the head |
| अर्थ (meaning) | to run in panic |
| English | to run helter-skelter |
| उदाहरण | आग लगते ही लोग सिर पर पैर रखकर भागे। |
| In English | As the fire started people ran helter-skelter. |
| **अनर्थ** | The posture is impossible, and that absurdity is the point: it is panic, not gymnastics. |

### सिरदर्द बनना

*sirdard bannā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to become a headache |
| अर्थ (meaning) | to be a nuisance |
| English | to be a pain |
| उदाहरण | यह मामला सिरदर्द बनता जा रहा है। |
| In English | This affair is becoming a pain. |
| **अनर्थ** | Not an illness; it is annoyance. |

### हाथ मलना

*hāth malnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to rub the hands |
| अर्थ (meaning) | to regret, to rue |
| English | to rue the day |
| उदाहरण | नौकरी छोड़ने के बाद वह हाथ मलता रहा। |
| In English | After quitting the job he kept ruing the day. |
| **अनर्थ** | Not warming one's hands; it is regret. |

### हाथ बँटाना

*hāth bāṃṭnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to divide the hand |
| अर्थ (meaning) | to share the work |
| English | to lend a hand |
| उदाहरण | माँ के काम में हाथ बँटाओ। |
| In English | Lend a hand with mother's work. |
| **अनर्थ** | Nothing is cut or divided; it means helping. |

### हाथ साफ़ होना

*hāth sāf honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to have clean hands |
| अर्थ (meaning) | to be light-fingered, a thief |
| English | to be light-fingered |
| उदाहरण | उस नौकर के हाथ साफ़ हैं। |
| In English | That servant is light-fingered. |
| **अनर्थ** | This is the trap of the whole set: English 'clean hands' means innocent, but the Hindi phrase means a thief. A word-for-word translation reverses the meaning. |

### हवा में उड़ना

*havā meṃ uṛnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to fly in the air |
| अर्थ (meaning) | to be overjoyed |
| English | to be on cloud nine |
| उदाहरण | ख़बर सुनकर वह हवा में उड़ने लगा। |
| In English | At the news he was on cloud nine. |
| **अनर्थ** | Nobody flies; it is joy. |

### हिम्मत टूटना

*himmat ṭūṭnā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | for courage to break |
| अर्थ (meaning) | to lose heart |
| English | to lose heart |
| उदाहरण | असफलता से उसकी हिम्मत टूट गई। |
| In English | Failure made him lose heart. |
| **अनर्थ** | Nothing breaks physically; it is morale. |

### आँखें चुराना

*āṃkheṃ curānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to steal the eyes |
| अर्थ (meaning) | to avoid eye contact |
| English | to look away |
| उदाहरण | सवाल सुनकर वह आँखें चुराने लगा। |
| In English | At the question he began to look away. |
| **अनर्थ** | Not theft; it is evasion. |

### आँखें बिछाना

*āṃkheṃ bichānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to spread out the eyes |
| अर्थ (meaning) | to wait for someone eagerly |
| English | to await eagerly |
| उदाहरण | माँ रास्ते में आँखें बिछाए बैठी है। |
| In English | The mother sits waiting eagerly by the road. |
| **अनर्थ** | Physically impossible, and that is the intensity: it is longing, not an action. |

### ईंट से ईंट बजाना

*īṃṭ se īṃṭ bajānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to make one brick strike another |
| अर्थ (meaning) | to destroy utterly |
| English | to raze to the ground |
| उदाहरण | आंधी ने पूरा गाँव ईंट से ईंट बजा दिया। |
| In English | The storm razed the whole village. |
| **अनर्थ** | Not masonry; it is total destruction. |

### उँगली उठाना

*uṃglī uṭhānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to raise a finger |
| अर्थ (meaning) | to accuse, to blame publicly |
| English | to point the finger |
| उदाहरण | ग़लती पर सबने उसकी तरफ़ उँगली उठाई। |
| In English | For the mistake everyone pointed the finger at him. |
| **अनर्थ** | Not pointing at a direction; it is accusation. |

### कानों का कच्चा

*kānoṃ kā kaccā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | raw in the ears |
| अर्थ (meaning) | gullible, easily convinced |
| English | credulous |
| उदाहरण | वह कानों का कच्चा है, किसी की भी बात मान लेता है। |
| In English | He is credulous and believes whatever anyone says. |
| **अनर्थ** | Not hearing loss and not rawness; it is a mind too easily persuaded. |

### गले का हार होना

*gale kā hār honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to be a necklace for the throat |
| अर्थ (meaning) | to be very dear |
| English | to be the apple of one's eye |
| उदाहरण | वह अपनी माँ के गले का हार है। |
| In English | She is the apple of her mother's eye. |
| **अनर्थ** | Not jewellery; it is affection. |

### चिकना घड़ा होना

*ciknā ghaṛā honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to be a smooth pot |
| अर्थ (meaning) | to slip out of every blame |
| English | to be a slippery customer |
| उदाहरण | वह चिकना घड़ा है, कभी पकड़ में नहीं आता। |
| In English | He is a slippery customer; he is never caught. |
| **अनर्थ** | Not pottery and not oil; it is evasiveness. |

### टेढ़ी खीर

*ṭeṛhī khīr* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | a crooked kheer |
| अर्थ (meaning) | a difficult task |
| English | a hard nut to crack |
| उदाहरण | यह परीक्षा टेढ़ी खीर है। |
| In English | This exam is a hard nut to crack. |
| **अनर्थ** | Not food and not crookedness; the image is a dish that will not go down easily. |

### ठोकर खाना

*ṭhokar khānā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to eat a kick |
| अर्थ (meaning) | to suffer setbacks |
| English | to come a cropper |
| उदाहरण | बड़े होकर उसने कई ठोकरें खाईं। |
| In English | Growing up he came a cropper many times. |
| **अनर्थ** | Nothing is eaten; it is failure and the lesson that follows. |

### धोबी का कुत्ता

*dhobī kā kuttā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | the washerman's dog |
| अर्थ (meaning) | one who belongs nowhere |
| English | neither here nor there |
| उदाहरण | वह धोबी का कुत्ता बन गया है — न घर का, न बाहर का। |
| In English | He has become the washerman's dog — belonging neither at home nor outside. |
| **अनर्थ** | Not about a dog; the dog goes to the river and to the house and belongs to neither. |

### नाक का बाल होना

*nāk kā bāl honā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to be a hair of the nose |
| अर्थ (meaning) | to be very dear or indispensable |
| English | to be indispensable |
| उदाहरण | वह अपने मालिक की नाक का बाल है। |
| In English | He is indispensable to his boss. |
| **अनर्थ** | Not a hair and not an irritation; it is closeness and dependence. |

### पत्थर की लकीर

*patthar kī lakīr* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | a line drawn in stone |
| अर्थ (meaning) | an unchangeable decision |
| English | set in stone |
| उदाहरण | उसका फ़ैसला पत्थर की लकीर है। |
| In English | His decision is set in stone. |
| **अनर्थ** | Not drawing; the permanence of stone is the meaning. |

### पानी फेरना

*pānī phernā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to turn the water |
| अर्थ (meaning) | to ruin, to undo a plan |
| English | to wreck |
| उदाहरण | उसकी एक ग़लती ने सारी मेहनत पर पानी फेर दिया। |
| In English | One mistake of his wrecked all the effort. |
| **अनर्थ** | Not irrigation; it is destruction of what was built. |

### बात का बतंगड़ बनाना

*bāt kā bataṃgaṛ bannā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | to make a batangar out of a remark |
| अर्थ (meaning) | to blow up a small matter |
| English | to make a mountain out of a molehill |
| उदाहरण | एक बात का बतंगड़ मत बनाओ। |
| In English | Do not blow a remark up into a mountain. |
| **अनर्थ** | बतंगड़ is not a thing; it is the inflated affair itself, so a literal rendering is meaningless. |

### भेड़ की खाल में भेड़िया

*bheṛ kī khāl meṃ bheṛiyā* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | a wolf in a sheep's skin |
| अर्थ (meaning) | a dangerous person pretending to be harmless |
| English | a wolf in sheep's clothing |
| उदाहरण | वह भेड़ की खाल में भेड़िया निकला। |
| In English | He turned out to be a wolf in sheep's clothing. |
| **अनर्थ** | Not animals; it is about a disguised person. |

### मुँह में राम, बगल में छुरी

*muṃh meṃ rām, bagal meṃ churī* · मुहावरा

| | |
|---|---|
| शब्दार्थ (literal) | Ram in the mouth, a knife at the side |
| अर्थ (meaning) | sweet words, hidden harm |
| English | a Judas kiss |
| उदाहरण | उस आदमी से बचो, उसके मुँह में राम और बगल में छुरी है। |
| In English | Beware of that man: he speaks sweetly and carries a knife. |
| **अनर्थ** | Not devotion and not a knife; it is deceit. |

### सीधी उँगली से घी निकलना

*sīdhī uṃglī se ghī nikalnā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | for ghee to come out of a straight finger |
| अर्थ (meaning) | straightforwardness gets results |
| English | straightforwardness pays |
| उदाहरण | सीधी उँगली से घी निकलता है, सीधे रहो। |
| In English | Straightforwardness pays — keep it simple. |
| **अनर्थ** | Not ghee and not fingers; it is a claim about honesty. |

### हाथी के दाँत खाने के और, दिखाने के और

*hāthī ke dāṃt khāne ke aur, dikhāne ke aur* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | an elephant's teeth: some for eating, others for showing |
| अर्थ (meaning) | double standards, one rule for show and another in practice |
| English | to say one thing and do another |
| उदाहरण | उसकी बातें और काम अलग-अलग हैं — हाथी के दाँत खाने के और, दिखाने के और। |
| In English | His words and his deeds differ — he says one thing and does another. |
| **अनर्थ** | Not about elephants; it is hypocrisy. |

### घर का भेदी लंका ढाए

*ghar kā bhedī laṃkā ḍhāe* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | the insider brings Lanka down |
| अर्थ (meaning) | betrayal from within destroys a house |
| English | the enemy within is the worst enemy |
| उदाहरण | घर का भेदी लंका ढाए — अपनों से बचो। |
| In English | The enemy within is the worst enemy — beware of your own. |
| **अनर्थ** | Not history or geography; it is a warning about insiders. |

### जैसी करनी वैसी भरनी

*jaisī karnī vaisī bharnī* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | as the doing, so the paying |
| अर्थ (meaning) | you get what you give |
| English | as you sow, so shall you reap |
| उदाहरण | जैसी करनी वैसी भरनी — आज उसे फल मिल गया। |
| In English | As you sow, so shall you reap — today he got his reward. |
| **अनर्थ** | Not about money; भरनी here is bearing the consequence. |

### नाच न जाने, आँगन टेढ़ा

*nāc na jāne, āṃgan ṭeṛhā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | does not know how to dance, the courtyard is crooked |
| अर्थ (meaning) | blaming the tools for one's own failure |
| English | a bad workman blames his tools |
| उदाहरण | खुद नहीं कर पाया और कहता है कि जगह ठीक नहीं — नाच न जाने, आँगन टेढ़ा। |
| In English | He could not do it and says the place is wrong — a bad workman blames his tools. |
| **अनर्थ** | Not about dancing or architecture; it is an excuse. |

### थोथा चना बाजे घना

*thothā canā bāje ghanā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | the hollow gram rattles loud |
| अर्थ (meaning) | those with least knowledge talk most |
| English | empty vessels make the most noise |
| उदाहरण | थोथा चना बाजे घना — ज़्यादा बोलने वाला ही कम जानता है। |
| In English | Empty vessels make the most noise — the loudest usually knows least. |
| **अनर्थ** | Not about pulses or sound; it is a judgement about people. |

### साँप भी मर जाए, लाठी भी न टूटे

*sāṃp bhī mar jāe, lāṭhī bhī na ṭūṭe* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | the snake dies and the stick does not break |
| अर्थ (meaning) | to solve a problem with no collateral damage |
| English | a clean solution |
| उदाहरण | ऐसा हल निकालो कि साँप भी मर जाए और लाठी भी न टूटे। |
| In English | Find a solution where the problem ends and nothing else is damaged. |
| **अनर्थ** | Not about snakes; it is a demand for a solution that costs nothing. |

### दूध का दूध, पानी का पानी

*dūdh kā dūdh, pānī kā pānī* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | milk to milk, water to water |
| अर्थ (meaning) | exact and clear justice, everything in its place |
| English | to give each its due |
| उदाहरण | जाँच में दूध का दूध, पानी का पानी हो गया। |
| In English | The inquiry gave each its due. |
| **अनर्थ** | Not about a drink; it is about separating truth from falsehood. |

### आम के आम, गुठलियों के दाम

*ām ke ām, guṭhliyoṃ ke dām* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | mangoes and the price of the stones too |
| अर्थ (meaning) | double benefit from one deal |
| English | to have it both ways |
| उदाहरण | इस सौदे में आम के आम, गुठलियों के दाम मिल गए। |
| In English | In this deal he had it both ways. |
| **अनर्थ** | Not fruit-selling; it is profit on both sides of a bargain. |

### चिराग़ तले अंधेरा

*cirāġ tale aṃdherā* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | darkness under the lamp |
| अर्थ (meaning) | a blind spot right next to you |
| English | the darkest place is under the candlestick |
| उदाहरण | अपने ही घर की ग़लती नहीं दिखी — चिराग़ तले अंधेरा। |
| In English | He could not see the fault in his own house — the darkest place is under the candlestick. |
| **अनर्थ** | Not about light; it is about what closeness hides. |

### बंदर क्या जाने अदरक का स्वाद

*baṃdar kyā jāne adrak kā svād* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | what does a monkey know of the taste of ginger |
| अर्थ (meaning) | the ignorant cannot value quality |
| English | casting pearls before swine |
| उदाहरण | उसे अच्छी किताब की क़दर क्या — बंदर क्या जाने अदरक का स्वाद। |
| In English | What would he know of a good book — pearls before swine. |
| **अनर्थ** | Not about monkeys or ginger; it is about the inability to value. |

### अब पछताए होत क्या, जब चिड़ियाँ चुग गईं खेत

*ab pachatāe hot kyā, jab ciṛiyāṃ cug gaīṃ khet* · लोकोक्ति

| | |
|---|---|
| शब्दार्थ (literal) | what is the use of repenting now, when the birds have eaten the field |
| अर्थ (meaning) | regret after the loss is useless |
| English | too late to lock the stable |
| उदाहरण | नुक़सान के बाद रोने से क्या — अब पछताए होत क्या। |
| In English | What is the use of weeping after the loss — it is too late to lock the stable. |
| **अनर्थ** | Not farming; it is about the uselessness of late regret. |

---

## Part 7 · Meanings — अर्थ और अनर्थ

### 7.1 One Hindi word, several English words (polysemy)

#### कल — *kal*

| English | When |
|---|---|
| yesterday | with a past-tense verb |
| tomorrow | with a future-tense verb |

- उदाहरण: कल वह आया। / कल वह आएगा।
- In English: He came yesterday. / He will come tomorrow.
- **अनर्थ**: Translating कल as 'tomorrow' inside a past sentence reverses the meaning completely. The verb, not the adverb, decides.

#### आम — *ām*

| English | When |
|---|---|
| mango | as a noun |
| common, ordinary | as an adjective |

- उदाहरण: आम खाओ। / यह आम बात है।
- In English: Eat a mango. / This is a common matter.
- **अनर्थ**: 'This is a mango matter' is the literal wreck of the second sentence.

#### अर्थ — *arth*

| English | When |
|---|---|
| meaning | in grammar and literature |
| wealth, money | in economics and scripture |
| purpose, goal | in philosophy |

- उदाहरण: शब्द का अर्थ क्या है? / अर्थ के बिना जीवन सूना है।
- In English: What is the meaning of the word? / Life is empty without purpose.
- **अनर्थ**: Its own opposite is built in: अर्थ is meaning, and अनर्थ — the same word with अन् — is meaninglessness and ruin.

#### बस — *bas*

| English | When |
|---|---|
| bus | as a noun |
| enough, stop | as an interjection |
| only | before a noun or number |

- उदाहरण: बस आ रही है। / बस, अब चलो। / बस दो लोग आए।
- In English: The bus is coming. / Enough, let's go now. / Only two people came.
- **अनर्थ**: 'Bus, now go' is what a machine translator produces for the second sentence.

#### पर — *par*

| English | When |
|---|---|
| on, at | postposition |
| but | conjunction |
| wing, feather | as a noun |

- उदाहरण: मेज़ पर रखो। / वह आया, पर देर से। / पक्षी के पर।
- In English: Put it on the table. / He came, but late. / The bird's wings.
- **अनर्थ**: Choosing 'but' for a postposition turns a location into a contrast.

#### मत — *mat*

| English | When |
|---|---|
| do not | before a verb |
| opinion | as a noun |
| vote | in elections |

- उदाहरण: मत जाओ। / मेरा मत पूछो। / अपना मत दो।
- In English: Do not go. / Ask my opinion. / Cast your vote.
- **अनर्थ**: Reading 'opinion' in 'मत जाओ' produces nonsense; the position before a verb decides.

#### कर — *kar*

| English | When |
|---|---|
| do (verb root) | before a tense ending |
| tax | as a noun |
| hand | in poetry and compounds |

- उदाहरण: यह करो। / आयकर भरो। / कर कमल।
- In English: Do this. / Pay income tax. / Lotus hands.
- **अनर्थ**: 'Do this' and 'tax' share a spelling; only syntax separates them.

#### मन — *man*

| English | When |
|---|---|
| mind | as a noun |
| maund (a weight, about 40 kg) | in trade |

- उदाहरण: मन लगाकर पढ़ो। / दो मन चावल।
- In English: Study with your mind on it. / Two maunds of rice.
- **अनर्थ**: 'Two minds of rice' is the literal failure.

#### सीधा — *sīdhā*

| English | When |
|---|---|
| straight | about a line or route |
| simple, plain | about a task |
| naive, easily fooled | about a person |

- उदाहरण: सीधा रास्ता। / सीधा सवाल। / वह बहुत सीधा है।
- In English: A straight road. / A simple question. / He is very naive.
- **अनर्थ**: Calling a person 'straight' in English is a compliment; सीधा as a character trait usually means too trusting.

#### तेज़ — *tez*

| English | When |
|---|---|
| fast | about movement |
| sharp | about a blade or a mind |
| spicy | about food |
| loud | about sound |

- उदाहरण: तेज़ गाड़ी। / तेज़ चाकू। / तेज़ खाना। / तेज़ आवाज़।
- In English: A fast car. / A sharp knife. / Spicy food. / A loud voice.
- **अनर्थ**: One English word cannot carry all four; picking 'fast' for food gives 'fast food', which is a different thing entirely.

#### हल्का — *halkā*

| English | When |
|---|---|
| light (weight) | about weight |
| mild | about taste or illness |
| pale | about colour |
| easy, slight | about work |

- उदाहरण: हल्का बस्ता। / हल्का बुख़ार। / हल्का नीला। / हल्का काम।
- In English: A light bag. / A mild fever. / Pale blue. / Easy work.
- **अनर्थ**: 'Light blue' works by luck; 'light fever' does not exist in English.

#### भारी — *bhārī*

| English | When |
|---|---|
| heavy | about weight |
| serious, grave | about a matter |
| expensive | about price |

- उदाहरण: भारी पत्थर। / भारी मुद्दा। / भारी क़ीमत।
- In English: A heavy stone. / A serious issue. / A high price.
- **अनर्थ**: 'Heavy price' survives in English, but 'heavy issue' does not mean grave.

#### ठीक — *ṭhīk*

| English | When |
|---|---|
| correct | about an answer |
| fine, well | about health |
| to repair | with करना |

- उदाहरण: जवाब ठीक है। / मैं ठीक हूँ। / गाड़ी ठीक करो।
- In English: The answer is correct. / I am fine. / Repair the car.
- **अनर्थ**: 'I am correct' is the literal mistranslation of मैं ठीक हूँ.

#### दिल — *dil*

| English | When |
|---|---|
| heart (organ) | in medicine |
| courage | in idioms |
| desire, affection | in idioms |

- उदाहरण: दिल की बीमारी। / दिल बड़ा करो। / दिल लगाना।
- In English: Heart disease. / Be generous (big-hearted). / To become attached.
- **अनर्थ**: Translating दिल बड़ा करो as 'make the heart big' loses 'be generous' entirely.

#### जी — *jī*

| English | When |
|---|---|
| honorific particle after a name | with names |
| self, mind | in compounds |
| yes (respectful assent) | as a reply |

- उदाहरण: राम जी आए। / जी घबराता है। / जी, बिलकुल।
- In English: Ram ji has come. / The heart is uneasy. / Yes, absolutely.
- **अनर्थ**: Translating जी as 'life' is a classic error; it is a particle of respect, not the noun.

#### खाना — *khānā*

| English | When |
|---|---|
| food, meal | as a noun |
| to eat | as a verb |

- उदाहरण: खाना बनाओ। / खाना खाओ।
- In English: Cook the food. / Eat your food.
- **अनर्थ**: 'Cook to eat' is what the noun-verb confusion produces.

#### पीना — *pīnā*

| English | When |
|---|---|
| to drink | with liquids |
| to smoke | with सिगरेट, बीड़ी |

- उदाहरण: पानी पीना। / सिगरेट पीना।
- In English: To drink water. / To smoke a cigarette.
- **अनर्थ**: 'To drink a cigarette' is the literal failure; Hindi uses one verb for both.

#### लगना — *lagnā*

| English | When |
|---|---|
| to feel, to seem | with an adjective |
| to be attached | with मन |
| to cost | with a price |
| to take (time) | with time |

- उदाहरण: अच्छा लगता है। / मन लगता है। / दो रुपये लगे। / दो घंटे लगे।
- In English: It feels good. / The mind is engaged. / It cost two rupees. / It took two hours.
- **अनर्थ**: One Hindi verb, four English verbs; picking 'feel' everywhere produces 'it felt two hours'.

#### बनना — *bannā*

| English | When |
|---|---|
| to become | with a noun or adjective |
| to be made | about a thing |

- उदाहरण: वह डॉक्टर बना। / खाना बना।
- In English: He became a doctor. / The food was made.
- **अनर्थ**: 'The food became' is incomplete in English; the passive is the right reading.

#### उठाना — *uṭhānā*

| English | When |
|---|---|
| to lift, to pick up | about an object |
| to raise (a price, a question) | about an abstract |
| to wake someone | about a person |

- उदाहरण: पत्थर उठाओ। / सवाल उठाओ। / उसे उठाओ।
- In English: Lift the stone. / Raise the question. / Wake him up.
- **अनर्थ**: 'Lift the question' is not English; the abstract sense needs 'raise'.

#### देना — *denā*

| English | When |
|---|---|
| to give | as a main verb |
| light verb completing another verb | after a noun or root |

- उदाहरण: किताब दो। / याद दो। / बता दो।
- In English: Give the book. / Remind me. / Just tell me.
- **अनर्थ**: 'Give memory' and 'give tell' are what word-by-word translation produces for the light-verb uses.

#### चलना — *calnā*

| English | When |
|---|---|
| to walk | about a person |
| to run, to work | about a machine |
| to be valid, to be in force | about a rule |

- उदाहरण: वह चलता है। / गाड़ी चलती है। / यह नियम चलता है।
- In English: He walks. / The car runs. / This rule is in force.
- **अनर्थ**: 'The rule walks' — the third sense is invisible to a literal translator.

#### निकलना — *nikalnā*

| English | When |
|---|---|
| to come out | about a place |
| to leave | about a journey |
| to turn out, to prove | about a result |

- उदाहरण: घर से निकलो। / अभी निकलो। / वह झूठा निकला।
- In English: Come out of the house. / Leave now. / He turned out to be a liar.
- **अनर्थ**: 'He came out a liar' is understandable but wrong in register; the sense is 'turned out'.

#### छोड़ना — *choṛnā*

| English | When |
|---|---|
| to leave (a place or thing) | with an object |
| to quit | with a job or habit |
| to release | with a captive |

- उदाहरण: उसे छोड़ो। / नौकरी छोड़ो। / पक्षी छोड़ो।
- In English: Leave him alone. / Quit the job. / Release the bird.
- **अनर्थ**: One English verb per sense; 'quit him' and 'release the job' both misfire.

#### भरना — *bharnā*

| English | When |
|---|---|
| to fill | with a container |
| to pay (a bill, a tax) | with money |
| to stuff | with food |

- उदाहरण: बोतल भरो। / बिल भरो। / पेट भरो।
- In English: Fill the bottle. / Pay the bill. / Stuff your stomach.
- **अनर्थ**: 'Fill the bill' exists in English but means something else entirely.

#### टूटना — *ṭūṭnā*

| English | When |
|---|---|
| to break | about an object |
| to be broken (of a promise, a heart) | figurative |

- उदाहरण: गिलास टूटा। / दिल टूटा। / वादा टूटा।
- In English: The glass broke. / The heart was broken. / The promise was broken.
- **अनर्थ**: English uses three different verbs; one Hindi verb covers all three.

#### जाना — *jānā*

| English | When |
|---|---|
| to go | as a main verb |
| completive light verb | after another root |

- उदाहरण: वह गया। / वह मर गया। / खा गया।
- In English: He went. / He died. / He ate it up.
- **अनर्थ**: 'He went dead' is the literal wreck of मर गया.

#### आना — *ānā*

| English | When |
|---|---|
| to come | as a main verb |
| to know how to | with an infinitive |
| to be due | about a turn or a bill |

- उदाहरण: वह आया। / मुझे हिन्दी आती है। / बारी आई।
- In English: He came. / I know Hindi. / The turn came.
- **अनर्थ**: 'Hindi comes to me' is the literal form; the meaning is 'I know Hindi'.

#### मिलना — *milnā*

| English | When |
|---|---|
| to meet | about people |
| to get, to receive | about a thing |
| to be found | about an object |

- उदाहरण: कल मिलेंगे। / मुझे किताब मिली। / चाबी मिल गई।
- In English: We will meet tomorrow. / I got the book. / The key was found.
- **अनर्थ**: 'The key met' is the literal error; a thing does not meet.

#### देखना — *dekhnā*

| English | When |
|---|---|
| to see, to look | as a main verb |
| to look after | with a person |
| to consider | in deliberation |

- उदाहरण: फ़िल्म देखो। / बच्चे को देखो। / मैं देखता हूँ।
- In English: Watch the film. / Look after the child. / I will see (about it).
- **अनर्थ**: 'See the child' for 'look after the child' is a real mistranslation, not a stylistic one.

#### समझना — *samajhnā*

| English | When |
|---|---|
| to understand | with a clause |
| to take someone for something | with a complement |

- उदाहरण: मैं समझा। / मैंने उसे भाई समझा।
- In English: I understood. / I took him for a brother.
- **अनर्थ**: 'I understood him a brother' — the second sense needs 'took for'.

#### मानना — *mānnā*

| English | When |
|---|---|
| to believe, to accept | with a statement |
| to consider | with a complement |
| to obey | about a person |

- उदाहरण: यह मान लो। / उसे अपना भाई मानो। / माँ की बात मानो।
- In English: Accept this. / Consider him your brother. / Obey your mother.
- **अनर्थ**: 'Believe your mother's words' is right; 'believe your mother' is not the same claim.

#### रहना — *rahnā*

| English | When |
|---|---|
| to stay, to live | as a main verb |
| continuous auxiliary | after a root |
| to remain | about a state |

- उदाहरण: दिल्ली में रहता हूँ। / वह पढ़ रहा है। / बाक़ी रह गया।
- In English: I live in Delhi. / He is reading. / The rest remained.
- **अनर्थ**: Reading रहा as 'stayed' turns 'he is reading' into 'he stayed reading'.

#### डालना — *ḍālnā*

| English | When |
|---|---|
| to put, to pour | with a container |
| to add (an ingredient) | in cooking |
| to throw in | figurative |

- उदाहरण: चाय में चीनी डालो। / नमक डालो। / नज़र डालो।
- In English: Put sugar in the tea. / Add salt. / Take a look.
- **अनर्थ**: 'Put a look' is the literal failure of नज़र डालो.

#### लेना — *lenā*

| English | When |
|---|---|
| to take | as a main verb |
| to buy | in a shop |
| light verb | after another root |

- उदाहरण: किताब लो। / दो किलो लो। / सीख लो।
- In English: Take the book. / Buy two kilos. / Learn it properly.
- **अनर्थ**: 'Take two kilos' is understandable; 'buy' is what is meant.

#### हाथ — *hāth*

| English | When |
|---|---|
| hand | anatomy |
| arm | the whole limb |
| help | in idioms |

- उदाहरण: हाथ धोओ। / हाथ पकड़ो। / हाथ बँटाओ।
- In English: Wash your hands. / Hold my hand. / Lend a hand.
- **अनर्थ**: English splits hand and arm; Hindi does not, so 'arm' must be inferred from context.

#### सिर — *sir*

| English | When |
|---|---|
| head | anatomy |
| top | about a page or a list |

- उदाहरण: सिर में दर्द है। / पन्ने के सिर पर।
- In English: I have a headache. / At the top of the page.
- **अनर्थ**: 'Head of the page' works in English by luck; 'head ache' does not.

#### पैर — *pair*

| English | When |
|---|---|
| foot | the part that touches the ground |
| leg | the whole limb |

- उदाहरण: पैर में चोट है। / पैर लंबे हैं।
- In English: The foot is hurt. / The legs are long.
- **अनर्थ**: 'Long feet' is the literal error; the sense is legs.

#### चाहिए — *cāhie*

| English | When |
|---|---|
| want | with a thing |
| need | with a necessity |
| should, ought | with a verb |

- उदाहरण: मुझे चाय चाहिए। / डॉक्टर चाहिए। / तुम्हें जाना चाहिए।
- In English: I want tea. / A doctor is needed. / You should go.
- **अनर्थ**: 'You want to go' and 'you should go' are different claims; चाहिए with a verb is obligation, not desire.

#### लगता है — *lagtā hai*

| English | When |
|---|---|
| it seems | with a clause |
| it takes (time, money) | with a quantity |

- उदाहरण: लगता है वह आएगा। / दो घंटे लगते हैं।
- In English: It seems he will come. / It takes two hours.
- **अनर्थ**: 'It seems two hours' is what a literal reading of the second sentence gives.

### 7.2 One English word, several Hindi relations (kinship)

| हिन्दी | Roman | English says | What it precisely means | अनर्थ |
|---|---|---|---|---|
| **चाचा** | cācā | uncle | father's younger brother | 'Uncle' erases the side of the family and the age order. Hindi keeps both, and the terms are not interchangeable. |
| **ताऊ** | tāū | uncle | father's elder brother | Calling a ताऊ 'uncle' loses that he is the elder brother of the father, which decides his standing in the family. |
| **मामा** | māmā | uncle | mother's brother | 'Uncle' hides the mother's side — in many families the single most important distinction. |
| **फूफा** | phūphā | uncle | father's sister's husband | A relation by marriage, not by blood; 'uncle' cannot say so. |
| **मौसा** | mausā | uncle | mother's sister's husband | Again by marriage, again on the mother's side; English collapses all five into one word. |
| **चाची** | cācī | aunt | father's younger brother's wife | 'Aunt' does not say whose wife, which in Hindi decides how you address her. |
| **बुआ** | buā | aunt | father's sister | A blood relation on the father's side; 'aunt' cannot distinguish her from a चाची. |
| **मौसी** | mausī | aunt | mother's sister | The mother's side again; a translated 'aunt' loses it. |
| **दादा** | dādā | grandfather | father's father | English 'grandfather' hides the paternal side; the Hindi term also carries authority in the family. |
| **नाना** | nānā | grandfather | mother's father | A different house, a different set of obligations — invisible in translation. |
| **जेठ** | jeṭh | brother-in-law | husband's elder brother | 'Brother-in-law' can mean four different Hindi relations; here it decides who is addressed with respect. |
| **देवर** | devar | brother-in-law | husband's younger brother | The age order is the meaning; dropping it changes the relationship entirely. |
| **साला** | sālā | brother-in-law | wife's brother | It is also a mild abuse in banter, which 'brother-in-law' never is. |
| **ननद** | nanad | sister-in-law | husband's sister | 'Sister-in-law' also covers बहू and भाभी; the Hindi word is only the husband's sister. |
| **समधी** | samadhī | no English word | the father of one's child's spouse | English has no term at all, so a translator must write a phrase — and usually writes 'in-law', which is not it. |
| **भतीजा / भांजा** | bhatījā / bhāṃjā | nephew | brother's son / sister's son | English has one nephew; Hindi has two, and the difference decides inheritance and ritual duty. |
| **सगा / सौतेला** | sagā / sautelā | own / step | full relation / relation through remarriage | Translating सौतेला as 'own' is a serious error; it is the opposite. |

### 7.3 Traps — where word-for-word translation is wrong

| हिन्दी | Roman | Wrong | Right | Why |
|---|---|---|---|---|
| **क्या** | kyā | what (always) | what / a yes-no question marker / a rhetorical 'really?' | At the start of a sentence it turns the clause into a question and adds no 'what': क्या आप आए? is 'Did you come?', not 'What you came?' |
| **ही** | hī | only | only / very / just (emphasis), placed after the word it limits | अभी ही means 'just now'; वह ही means 'he himself'. Position carries the meaning. |
| **भी** | bhī | also (always) | also / even | उसने भी कहा can be 'he too said it' or, with stress, 'even he said it'. |
| **तो** | to | then (always) | then / indeed / as for | मुझे तो नहीं पता is 'I for one don't know', not 'then I don't know'. |
| **वाला** | vālā | one who is | a suffix of the doer, the thing, or the future | आने वाला is 'the one who is coming'; करने वाला is 'the doer'. It is not a word to be translated alone. |
| **अच्छा** | acchā | good | good / fine / OK / oh really? (as an interjection) | A rising अच्छा? means 'is that so?', which 'good' cannot say. |
| **बहुत** | bahut | very | very / a lot / many | बहुत लोग is 'many people'; 'very people' is the literal failure. |
| **थोड़ा** | thoṛā | little (small) | a little / some / slightly | थोड़ा पानी is 'a little water', not 'small water'. |
| **नहीं / ना / मत** | nahīṃ / nā / mat | not (all three) | नहीं = no/not; ना = tag question or informal no; मत = prohibitive 'do not' | मत जाओ is 'do not go'; नहीं जाओ is not idiomatic. The choice is grammatical, not stylistic. |
| **आप / तुम / तू** | āp / tum / tū | you (all three) | polite you / familiar you / intimate you | English 'you' erases the respect level, and Hindi verb agreement depends on it: आप हैं, तुम हो, तू है. |
| **अपना** | apnā | own (only) | one's own, and it agrees with the thing owned, not the owner | उसने अपनी किताब पढ़ी — अपनी is feminine because किताब is, even though the owner is masculine. 'His own book' hides the agreement. |
| **कोई** | koī | someone | someone / anyone / some / any (in negatives and questions) | कोई नहीं is 'nobody'; translating कोई as 'someone' in a negative gives the opposite. |
| **कुछ** | kuch | something | something / anything / some / a little | कुछ नहीं is 'nothing'; the negative flips it. |
| **शादी** | śādī | marriage (the state) | wedding (the event); the state is विवाह or married life | 'My marriage is in December' is what a literal translation gives for दिसंबर में मेरी शादी है — the wedding is in December. |
| **कल** | kal | tomorrow | yesterday or tomorrow, decided by the tense | Repeated here because it is the single most common error: one word, two opposite days. |
| **अनर्थ** | anartha | no meaning | meaninglessness, but also mischief and ruin | In ordinary Hindi अनर्थ करना is 'to do harm', not 'to speak nonsense'. The philosophical sense and the everyday sense pull apart. |
| **साफ़** | sāf | clean | clean / clear / plain / outright | साफ़ इनकार is 'a flat refusal'; 'clean refusal' is not English. |
| **पक्का** | pakkā | ripe | ripe / firm / certain / permanent | पक्का इरादा is 'a firm intention', not a ripe one. |

---

## Part 8 · Grammar tables

### 8.1 Pronouns — सर्वनाम, every case

| हिन्दी | English | Person | Number | Gender | ने (erg) | को (dat) | का/की/के (gen) |
|---|---|---|---|---|---|---|---|
| **मैं** | i, me, my | 1 | sg | m | मैंने | मुझे | मेरा / मेरी |
| **हम** | we, us, our | 1 | pl | m | हमने | हमें | हमारा / हमारी |
| **आप** | you, your, yours | 2 | pl | m | आपने | आपको | आपका / आपकी |
| **वह** | he, him, his | 3 | sg | m | उसने | उसे | उसका / उसकी |
| **वह** | she, her, hers | 3 | sg | f | उसने | उसे | उसका / उसकी |
| **यह** | it, its, itself | 3 | sg | m | इसने | इसे | इसका / इसकी |
| **वे** | they, them, their | 3 | pl | m | उन्होंने | उन्हें | उनका / उनकी |
| **यह** | this, these | 3 | sg | m | इसने | इसे | इसका / इसकी |
| **वह** | that, those | 3 | sg | m | उसने | उसे | उसका / उसकी |
| **कोई** | someone, somebody | 3 | sg | m | किसी ने | किसी को | किसी का / किसी की |
| **सब** | everyone, everybody | 3 | pl | m | सबने | सबको | सबका / सबकी |
| **कुछ नहीं** | nothing | 3 | sg | m | कुछ नहीं | कुछ नहीं | कुछ नहीं / कुछ नहीं |

### 8.2 Prepositions → postpositions

| English | हिन्दी (postposition) |
|---|---|
| about | **के बारे में** |
| above | **के ऊपर** |
| after | **के बाद** |
| against | **के ख़िलाफ़** |
| among | **में से** |
| at | **पर** |
| before | **से पहले** |
| behind | **के पीछे** |
| below | **के नीचे** |
| beside | **के पास** |
| between | **के बीच** |
| by | **से** |
| during | **के दौरान** |
| for | **के लिए** |
| from | **से** |
| in | **में** |
| in front of | **के सामने** |
| inside | **के अंदर** |
| into | **में** |
| near | **के पास** |
| of | **का** |
| on | **पर** |
| onto | **पर** |
| outside | **के बाहर** |
| over | **के ऊपर** |
| since | **से** |
| through | **के ज़रिए** |
| to | **को** |
| towards | **की ओर** |
| under | **के नीचे** |
| until | **तक** |
| with | **के साथ** |
| without | **के बिना** |

### 8.3 Named clause patterns

- **dative experiencer** — The subject takes the dative (मुझे/उसे/हमें), the object stays direct, and पसंद agrees with the object.  
  English: like, love, enjoy, prefer · हिन्दी: मुझे चाय पसंद है
- **चाहिए** — No verb agreement: चाहिए is invariant and the subject is dative.  
  English: want · हिन्दी: मुझे पानी चाहिए
- **ज़रूरत** — The needed thing takes का/की/के, and है agrees with ज़रूरत (feminine).  
  English: need · हिन्दी: मुझे किताब की ज़रूरत है
- **possession** — के पास + होना; the possessor takes the genitive, not the nominative.  
  English: have · हिन्दी: मेरे पास किताब है
- **ergative perfective** — Transitive perfectives put ने on the subject and agree with the object.  
  English: transitive verb in the simple past · हिन्दी: मैंने किताब पढ़ी
- **no articles** — Hindi has no articles; 'a' survives only as the numeral एक.  
  English: a, an, the · हिन्दी: किताब मेज़ पर है

---

*Generated by `tools/build_full_set_doc.py` from `packs/hi/`. Regenerate after any change to the pack.*
