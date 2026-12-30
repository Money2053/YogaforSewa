// The order of the YCB syllabus for YPI (Level 1) and YWI (Level 2), as in the two PDF files given by the owner on 30 December 2026.
// U = names of the units. MAP = where the earlier chapters belong. NEW = chapters that were missing. PRACT = the practical syllabus.
import ypi from './ycb-ypi.mjs'; import ywi1 from './ycb-ywi-1.mjs'; import ywi2 from './ycb-ywi-2.mjs'; import ywi3 from './ycb-ywi-3.mjs';
export const NEW = { ypi, ywi: [...ywi1, ...ywi2, ...ywi3] };
export const FACT={ypi:{credits:12,time:'Not less than 200 hours. At the least 3 months part time or 1 month full time.'},ywi:{credits:24,time:'Not less than 400 hours. At the least 6 months part time or 3 months full time.'}};
export const U={ypi:['Introduction to Yoga and Yogic Practices','Introduction to Yoga Texts','Yoga for Health Promotion','Teaching Skills'],ywi:['Introduction to Yoga and Yogic Practices','Introduction to Yoga Texts','Yoga for Wellness','Teaching Skills']};
export const MAP={ypi:{
'what-is-yoga':[1,'1.1','Yoga: etymology, definitions, aim, objectives and misconceptions'],
'history-of-yoga':[1,'1.2','Yoga: its origin, history and development'],
'guiding-principles':[1,'1.3','Guiding principles for yoga practitioners'],
'body-and-mind-model':[1,'1.4','Principles of yoga: triguṇa, antaḥkaraṇa, three bodies and pañcakośa'],
'schools-of-yoga':[1,'1.5','Major schools of yoga: jñāna, bhakti, karma, Pātañjala, haṭha'],
'asana-pranayama-dhyana':[1,'1.6','Yoga practices for health and wellbeing'],
'cleansing-and-loosening':[1,'1.7','Ṣaṭkarma: meaning, purpose and significance'],
'practical-sun-salutation':[1,'1.8','Sūkṣma vyāyāma, sthūla vyāyāma and sūrya namaskāra'],
'practical-breath-meditation':[1,'1.10','Prāṇāyāma and dhyāna and their health benefits'],
'yoga-sutra-introduction':[2,'2.1','Pātañjala Yoga Sūtra, with sūtras 1.1 to 1.12'],
'bhagavad-gita-introduction':[2,'2.2','Bhagavad Gītā, with verses 2.47 to 2.50 and 2.70'],
'hatha-pradipika-introduction':[2,'2.3','Haṭha Pradīpikā'],
'food-in-yoga':[2,'2.5','Āhāra: mitāhāra and yuktāhāra'],
'bahiranga-antaranga':[2,'2.8','Bahiraṅga and antaraṅga yoga of Patañjali'],
'human-body-basics':[3,'3.1','Brief introduction to the human body'],
'attitudes-and-bhavana':[3,'3.3','Yogic positive attitudes: maitrī, karuṇā, muditā, upekṣā'],
'healthy-living-and-stress':[3,'3.8','Yogic management of stress and its consequences'],
'common-yoga-protocol':[4,'11.2','Teaching the yoga protocol to different groups'],
'practical-teaching-a-class':[4,'11.3','Preparation for a class and class management (11.3 and 11.5)'],
'practical-asana':[4,'11.6','Conducting a practical lesson'],
'safety-and-contraindications':[4,'11.6b','Precautions and contraindications of the practices']},
ywi:{
'sankhya-and-yoga':[1,'1.3','Sāṅkhya and Yoga darśana'],
'pranayama-bandha-mudra':[1,'1.12','Prāṇāyāma: meaning, definition, types and significance'],
'darshanas-and-aims':[2,'2.1','Prasthānatrayī, four puruṣārthas and the goal of life'],
'upanishads':[2,'2.2','Yoga in Kaṭha, Praśna and Taittirīya Upaniṣad'],
'bhagavad-gita-in-depth':[2,'2.3','Sthitaprajña, bhakti, karma and dhyāna in the Bhagavad Gītā'],
'yoga-sutra-klesha':[2,'2.10','Mental wellbeing according to Pātañjala Yoga'],
'hatha-texts':[2,'2.11','Haṭha yoga: tradition, texts and relation to rāja yoga'],
'movement-and-nerves':[3,'3.1','Human body and its nine major systems'],
'organs-and-hormones':[3,'3.3','Functions of the systems and homeostasis'],
'effects-of-practice':[3,'3.11','Health benefits of the practices'],
'common-health-concerns':[3,'3.13','Common diseases: prevention and management by yoga'],
'mind-and-stress':[3,'3.15','Stress and its yogic management'],
'yoga-for-groups':[4,'B 1.5','Teaching an individual, a small group and a large group'],
'practical-lesson-planning':[4,'B 1.6','Lecture with demonstration, and lesson plans (1.6 to 1.8)'],
'practical-advanced':[4,'B 1.9','Presenting kriyā, āsana, prāṇāyāma and dhyāna'],
'practical-observe-and-assess':[4,'B 1.10','Assessment of a class: finding and correcting mistakes']}};
// what the syllabus asks for inside an earlier chapter and what was missing there
export const EXTRA={
'body-and-mind-model':[['The three bodies','Vedānta speaks of three bodies. Sthūla śarīra is the physical body. Sūkṣma śarīra is the subtle body of prāṇa, senses, mind and intellect. Kāraṇa śarīra is the causal body, compared with deep sleep. The sheath of food belongs to the first body, the sheaths of prāṇa, mind and understanding to the second, and the sheath of joy to the third.']],
'yoga-sutra-introduction':[['Learning sūtras 1.1 to 1.12','The syllabus asks you to know the first twelve sūtras of chapter 1 by heart. They define yoga (1.2), describe the seer (1.3 and 1.4), name and explain the five movements of the mind (1.5 to 1.11) and give the two means, practice and letting go (1.12). Learn one sūtra a day. Listen, repeat aloud, write it, and say its meaning in your own words.']],
'bhagavad-gita-introduction':[['Learning the five verses','The syllabus names five verses of chapter 2: 47, 48, 49, 50 and 70. Verse 47 speaks of the right to action, 48 of evenness, 49 of taking refuge in understanding, 50 of skill in action, and 70 of peace, like the ocean that rivers fill while it stays still. Learn two lines at a time and keep the rhythm of the verse.']],
'practical-sun-salutation':[['Sūkṣma vyāyāma','Sūkṣma means subtle. These are small, repeated movements for neck, shoulders, trunk, knees and ankles, joined with breath and attention. Dhirendra Brahmachari put them in order in the 20th century. The syllabus names grīvā, bhujavallī, pūrṇa bhujā, kaṭi, jaṅghā, jānu, pādamūla and gulpha śakti vikāsaka. Each is shown in the practical part.'],['Sthūla vyāyāma','Sthūla means large. The two practices of the syllabus are sarvāṅga puṣṭi, a large sideways circle of the whole body, and hṛdgati, running on the spot. They raise pulse and breath and need more care with heart disease, high blood pressure and pain in back or knees.']],
'upanishads':[['Kaṭha, Praśna and Taittirīya','In the Kaṭha Upaniṣad (2.3.11) the steady holding of the senses is called yoga. In the Praśna Upaniṣad six students ask the sage Pippalāda six questions, among them how prāṇa arises, divides itself and supports the body, and what meditation on Om gives. The Taittirīya Upaniṣad leads from the sheath of food to the sheath of joy.'],['Pañcakośa viveka and ānanda mīmāṃsā','Bhṛgu asks his father what brahman is. He meditates and finds in turn food, prāṇa, mind, understanding and joy. This is the discernment of the five sheaths. Ānanda mīmāṃsā is an inquiry into joy. It begins with the joy of a healthy, young and wealthy person and counts upward step by step. At each step it says that the same joy belongs to one who knows the Veda and is free from desire.']],
'darshanas-and-aims':[['Prasthānatrayī','Three sources are the foundation of Vedānta: the Upaniṣads (śruti), the Brahma Sūtra (nyāya, reasoning) and the Bhagavad Gītā (smṛti). The great teachers of Vedānta explained them in their commentaries. Their common question is the goal of human life.']],
'movement-and-nerves':[['Nine major systems','Skeletal, muscular, nervous, endocrine, circulatory, respiratory, digestive, excretory and reproductive system are often counted as the nine major systems. Some books count the skin or the immune system separately. No system works alone. A single breath needs muscles, nerves, lungs, heart and blood.']],
'organs-and-hormones':[['Homeostasis','Homeostasis is the ability of the body to keep its inner conditions within narrow limits: temperature near 37 degrees, blood sugar, water, acidity and blood pressure. Sensors notice a change, a centre compares, and muscles or glands answer. Sweating in heat and shivering in cold are examples. Illness often means that this balance is disturbed.']]};
// verses that the syllabus names for an earlier chapter
export const VERSES={'yoga-sutra-introduction':['ys1.1','ys1.2','ys1.3','ys1.4','ys1.5','ys1.6','ys1.7','ys1.8','ys1.9','ys1.10','ys1.11','ys1.12'],'bhagavad-gita-introduction':['bg2.47','bg2.48','bg2.49','bg2.50','bg2.70']};
// practices for earlier chapters
export const CHX={'practical-sun-salutation':['sun','griva1','griva4','bhujavalli','purnabhuja','kati4','kati5','jangha','janu','padamula','gulpha','pushti','hridgati'],'cleansing-and-loosening':['kapala','neti','dhauti'],'practical-breath-meditation':['deep','nadi','shitali','bhramari','meditate','soham'],'asana-pranayama-dhyana':['tada','tree','cobra','nadi','meditate'],'pranayama-bandha-mudra':['ujjayi','shitali','sitkari','bhramari','nadi','deep'],'practical-advanced':['ardhamatsya','dhanura','viparita','mahamudra','yogamudra','kapala','nidra'],'practical-asana':['tada','tree','triangle','cobra','bridge','rest'],'common-yoga-protocol':['griva1','tada','tree','fold','ardhachakra','triangle','butterfly','vajra','ushtra','shashanka','cobra','shalabha','makara','bridge','uttanapada','ardhahala','pavana','rest','kapala','nadi','shitali','bhramari','meditate']};
// The practical syllabus. Each entry: [name in the syllabus, practice on this site]
const SK=[['Grīvā śakti vikāsaka I','griva1'],['Grīvā śakti vikāsaka II','griva2'],['Grīvā śakti vikāsaka III','griva3'],['Grīvā śakti vikāsaka IV','griva4'],['Bhujavallī śakti vikāsaka','bhujavalli'],['Pūrṇa bhujā śakti vikāsaka','purnabhuja'],['Kaṭi śakti vikāsaka I','kati1'],['Kaṭi śakti vikāsaka II','kati2'],['Kaṭi śakti vikāsaka III','kati3'],['Kaṭi śakti vikāsaka IV','kati4'],['Kaṭi śakti vikāsaka V','kati5'],['Jaṅghā śakti vikāsaka II A and B','jangha'],['Jānu śakti vikāsaka','janu'],['Pādamūla śakti vikāsaka A and B','padamula'],['Gulpha pāda pṛṣṭha pādatala śakti vikāsaka','gulpha'],['Sarvāṅga puṣṭi','pushti'],['Hṛdgati (engine daud)','hridgati']],B=[['Jālandhara bandha','jal'],['Uḍḍīyāna bandha','lift'],['Mūla bandha','mula']];
export const PRACT={ypi:[
['1','Prayer','Concept and recitation of praṇava and other hymns.',[['Praṇava','pranava'],['Hymns and prayers with folded hands','anjali']]],
['2','Yoga cleansing techniques','Knowledge of dhauti and neti, practice of kapālabhāti.',[['Dhauti (knowledge)','dhauti'],['Neti (knowledge)','neti'],['Kapālabhāti','kapala']]],
['3','Yogic sūkṣma vyāyāma and sthūla vyāyāma','Neck, shoulders, trunk, knees, ankles and whole body.',SK],
['4','Yogic sūrya namaskāra','',[['Sūrya namaskāra','sun']]],
['5.1','Yogāsana: standing','',[['Tāḍāsana','tada'],['Vṛkṣāsana','tree'],['Ardha cakrāsana','ardhachakra'],['Pādahastāsana','fold'],['Kaṭi cakrāsana','katichakra'],['Trikoṇāsana','triangle']]],
['5.2 to 5.5','Yogāsana: sitting and kneeling','',[['Daṇḍāsana','danda'],['Sukhāsana','sukha'],['Padmāsana','lotus'],['Vajrāsana','vajra'],['Bhadrāsana','butterfly'],['Maṇḍūkāsana','manduka'],['Uṣṭrāsana','ushtra'],['Śaśāṅkāsana','shashanka'],['Uttāna maṇḍūkāsana','uttanamanduka'],['Paścimottānāsana','seatfold'],['Pūrvottānāsana','purvottana'],['Vakrāsana','vakra'],['Gomukhāsana','gomukha']]],
['5.6','Yogāsana: on the belly','',[['Bhujaṅgāsana','cobra'],['Śalabhāsana','shalabha'],['Makarāsana','makara']]],
['5.7 and 5.8','Yogāsana: on the back','',[['Pavanamuktāsana','pavana'],['Uttānapādāsana','uttanapada'],['Ardha halāsana','ardhahala'],['Setubandhāsana','bridge'],['Viparītakaraṇī','viparita'],['Sarala matsyāsana','matsya'],['Śavāsana','rest']]],
['6','Preparatory breathing practices','Sectional breathing of belly, chest and upper chest, and yogic deep breathing.',[['Sectional and deep breathing','deep'],['Breathing with the diaphragm','belly']]],
['7','Prāṇāyāma','Concept of pūraka, recaka and kumbhaka. Practised here without kumbhaka.',[['Anuloma viloma, nāḍī śodhana','nadi'],['Śītalī','shitali'],['Bhrāmarī','bhramari']]],
['8','Understanding of bandha','Only with a teacher.',B],
['9','Understanding of mudrā','Hand gestures.',[['Chin','cin'],['Cinmaya','chinmaya'],['Brahma','brahma'],['Ādi','adi'],['Jñāna','jnana'],['Dhyāna','meditate'],['Nāsikā','nasika']]],
['10','Practices leading to meditation','Recitation of praṇava and so’ham, selected hymns, body and breath awareness, Yoga nidrā.',[['Praṇava','pranava'],['So’ham','soham'],['Body and breath awareness','aware'],['Yoga nidrā','nidra'],['Dhyāna','meditate']]]],
ywi:[
['1','Prayer','Praṇava, hymns, universal prayers, invocations and niṣpatti bhāva.',[['Praṇava','pranava'],['Hymns and prayers with folded hands','anjali']]],
['2','Yogic ṣaṭkarma','Neti and dhauti only under a qualified teacher.',[['Sūtra neti and jala neti','neti'],['Vamana dhauti (kuñjal)','dhauti'],['Kapālabhāti (vātakrama)','kapala']]],
['3','Yogic sūkṣma vyāyāma and sthūla vyāyāma','Neck, shoulders, trunk, knees, ankles and whole body.',SK],
['4','Yogic sūrya namaskāra with mantra','The twelve names of the sun are in chapter 1.9.',[['Sūrya namaskāra','sun']]],
['5.1 to 5.3','Yogāsana: standing','',[['Tāḍāsana','tada'],['Hastottānāsana','hasto'],['Vṛkṣāsana','tree'],['Ardha cakrāsana','ardhachakra'],['Pādahastāsana','fold'],['Trikoṇāsana','triangle'],['Pārśvakoṇāsana','sideangle'],['Kaṭi cakrāsana','katichakra']]],
['5.4 to 5.8','Yogāsana: sitting and kneeling','',[['Daṇḍāsana','danda'],['Padmāsana','lotus'],['Vajrāsana','vajra'],['Yogamudrāsana','yogamudra'],['Parvatāsana','parvata'],['Bhadrāsana','butterfly'],['Maṇḍūkāsana','manduka'],['Uṣṭrāsana','ushtra'],['Śaśāṅkāsana','shashanka'],['Uttāna maṇḍūkāsana','uttanamanduka'],['Paścimottānāsana','seatfold'],['Pūrvottānāsana','purvottana'],['Vakrāsana','vakra'],['Ardha matsyendrāsana','ardhamatsya'],['Gomukhāsana','gomukha']]],
['5.9','Yogāsana: on the belly','',[['Makarāsana','makara'],['Bhujaṅgāsana','cobra'],['Śalabhāsana','shalabha'],['Dhanurāsana','dhanura']]],
['5.10 to 5.12','Yogāsana: on the back','',[['Pavanamuktāsana','pavana'],['Pavanamuktāsana, one leg','pavanaone'],['Uttānapādāsana','uttanapada'],['Ardha halāsana','ardhahala'],['Setubandhāsana','bridge'],['Sarala matsyāsana','matsya'],['Śavāsana','rest']]],
['6','Preparatory breathing practices','',[['Sectional and deep breathing','deep'],['Anuloma viloma, nāḍī śodhana','nadi']]],
['7','Prāṇāyāma','Concept of pūraka, recaka and kumbhaka. Practised here without kumbhaka.',[['Ujjāyī','ujjayi'],['Śītalī','shitali'],['Sītkārī','sitkari'],['Bhrāmarī','bhramari']]],
['8','Concept and demonstration of bandha','Only with a teacher.',B],
['9','Concept and demonstration of mudrā','',[['Yoga mudrā','yogamudra'],['Mahāmudrā','mahamudra'],['Viparītakaraṇī mudrā','viparita']]],
['10','Practices leading to dhyāna','Body and breath awareness, Yoga nidrā, antarmauna, praṇava and so’ham, hymns, practice of dhyāna.',[['Body and breath awareness','aware'],['Yoga nidrā','nidra'],['Antarmauna','mauna'],['Praṇava','pranava'],['So’ham','soham'],['Dhyāna','meditate']]]]};
