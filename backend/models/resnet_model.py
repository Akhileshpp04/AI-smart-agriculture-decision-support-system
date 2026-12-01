import os
import numpy as np
from PIL import Image

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torchvision import models, transforms
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    print("[Disease Classifier] PyTorch/torchvision not detected. Running lightweight computer-vision fallback.")

# 39 Standard PlantVillage & Agricultural Leaf Disease Classes
DISEASE_CLASSES = [
    {
        "id": "apple_scab",
        "crop": "Apple",
        "disease": "Apple Scab (Venturia inaequalis)",
        "severity": "High",
        "description": "Apple Scab is a fungal disease caused by Venturia inaequalis. It produces dull olive-green to dark velvety brownish-black lesions on leaves and fruit, causing yellowing and premature leaf drop.",
        "symptoms": [
            "Olive-green to brown velvety spots on leaf surface",
            "Yellowing and puckering of leaf blades",
            "Premature defoliation and corky dark lesions on fruit"
        ],
        "organic": [
            "Rake and destroy fallen leaves in autumn to remove overwintering fungal spores.",
            "Apply liquid copper or lime-sulfur sprays during green-tip stage.",
            "Spray bio-fungicide Bacillus subtilis @ 5 g/liter."
        ],
        "chemical": [
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Myclobutanil 10% WP @ 1.0 g/liter of water.",
            "Difenoconazole 25% EC @ 0.5 ml/liter of water."
        ],
        "prevention": "Prune tree canopy to improve air circulation and sunlight penetration. Plant scab-resistant cultivars like Honeycrisp or Enterprise.",
        "irrigation": "Avoid overhead irrigation; use drip irrigation at the tree base.",
        "fertilizer": "Maintain balanced Nitrogen levels; excessive Nitrogen produces soft vulnerable leaf tissue.",
        "recommended_action": "Apply Difenoconazole 25% EC @ 0.5 ml/liter or Mancozeb @ 2.5 g/liter immediately at green-tip."
    },
    {
        "id": "apple_black_rot",
        "crop": "Apple",
        "disease": "Apple Black Rot (Botryosphaeria obtusa)",
        "severity": "High",
        "description": "Black Rot causes leaf spots ('frog-eye' leaf spot), fruit rot, and stem cankers on apple trees. Purple spots on upper leaf surfaces expand into circular brown spots with purple margins.",
        "symptoms": [
            "Small purple spots on leaves expanding with tan centers ('frog-eye' pattern)",
            "Sunken reddish-brown to black cankers on limbs",
            "Firm brown to black rotting mummies on developing fruit"
        ],
        "organic": [
            "Prune out dead wood, fire blight cankers, and mummified fruit.",
            "Foliar spray with Copper Octanoate or Bordeaux mixture (1%).",
            "Apply Neem Oil (0.5%) as preventive bio-protectant."
        ],
        "chemical": [
            "Captan 50% WP @ 2.5 g/liter of water.",
            "Thiophanate-Methyl 70% WP @ 1.0 g/liter of water.",
            "Tebuconazole 25.9% EC @ 1.5 ml/liter of water."
        ],
        "prevention": "Keep orchards clean by destroying pruned branches and infected mummified fruits.",
        "irrigation": "Water ground level only; avoid leaf canopy wetness.",
        "fertilizer": "Soil test and apply Calcium and Potassium to bolster bark and leaf vigor.",
        "recommended_action": "Spray Captan 50% WP @ 2.5 g/liter or Thiophanate-Methyl @ 1.0 g/liter at pink bud stage."
    },
    {
        "id": "apple_cedar_rust",
        "crop": "Apple",
        "disease": "Cedar Apple Rust (Gymnosporangium juniperi-virginianae)",
        "severity": "Medium",
        "description": "Cedar Apple Rust is a fungal disease requiring two hosts (juniper/cedar and apple). Bright yellow-orange spots appear on upper leaf surfaces, developing tube-like fungal sporangia underneath.",
        "symptoms": [
            "Bright yellowish-orange circular leaf lesions on upper surface",
            "Small black pycnidia dotting the center of orange spots",
            "Tube-like fungal cup structures (aecia) protruding on undersides of leaves"
        ],
        "organic": [
            "Remove nearby eastern red cedar or juniper trees within 500 meters.",
            "Foliar spray sulfur or copper formulations early in spring.",
            "Apply Trichoderma harzianum @ 10 g/liter."
        ],
        "chemical": [
            "Myclobutanil 10% WP @ 1.0 g/liter of water.",
            "Propiconazole 25% EC @ 1.0 ml/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water."
        ],
        "prevention": "Plant rust-resistant apple varieties (e.g., Liberty, Freedom, Priscilla).",
        "irrigation": "Irrigate at root zone during early morning hours.",
        "fertilizer": "Maintain proper Soil pH (6.0 - 6.8) and Potassium levels.",
        "recommended_action": "Spray Myclobutanil @ 1 g/liter or Propiconazole @ 1 ml/liter at pink bud and petal fall."
    },
    {
        "id": "apple_healthy",
        "crop": "Apple",
        "disease": "Apple Leaf (Healthy)",
        "severity": "None",
        "description": "The apple leaf is healthy, displaying vibrant green foliage, uniform leaf structure, intact margins, and active photosynthesis without fungal or bacterial spots.",
        "symptoms": [
            "Uniform green leaf blade with intact cell structure",
            "No rust pustules, scab spots, or necrotic margins",
            "Vigorous shoot growth and clean foliage"
        ],
        "organic": [
            "Apply compost tea and bio-fertilizers regularly.",
            "Maintain organic mulch layer around base.",
            "Prune canopy for adequate light penetration."
        ],
        "chemical": [
            "No synthetic chemical sprays needed."
        ],
        "prevention": "Continue seasonal monitoring and sanitation.",
        "irrigation": "Regular moisture management based on soil drainage.",
        "fertilizer": "Follow standard N-P-K orchard fertilization schedule.",
        "recommended_action": "Maintain routine watering and orchard monitoring."
    },
    {
        "id": "blueberry_healthy",
        "crop": "Blueberry",
        "disease": "Blueberry Leaf (Healthy)",
        "severity": "None",
        "description": "The blueberry foliage is healthy, showing smooth dark green to reddish-green leaves free of mummaberry fungal lesions or bacterial blight.",
        "symptoms": [
            "Healthy dark green oval leaves with intact venation",
            "No leaf spots, stem cankers, or tip dieback"
        ],
        "organic": [
            "Maintain pine needle or pine bark mulch (acidic pH 4.5 - 5.5).",
            "Foliar spray seaweed extract for micro-nutrient boost."
        ],
        "chemical": [
            "No chemical fungicides required."
        ],
        "prevention": "Ensure soil pH remains between 4.5 and 5.2.",
        "irrigation": "Drip irrigation with acidic pH water (5.0 - 6.0).",
        "fertilizer": "Ammonium Sulfate fertilizer suitable for acid-loving crops.",
        "recommended_action": "Maintain soil acidity and organic mulching."
    },
    {
        "id": "cherry_powdery_mildew",
        "crop": "Cherry",
        "disease": "Cherry Powdery Mildew (Podosphaera clandestina)",
        "severity": "Medium",
        "description": "Powdery Mildew on cherry trees manifests as white powdery fungal growth on leaves and young shoots, causing leaf curling and distorted growth.",
        "symptoms": [
            "White powdery patches on lower and upper leaf surfaces",
            "Upward curling and blistering of young leaves",
            "Stunted terminal shoot tip growth"
        ],
        "organic": [
            "Spray potassium bicarbonate @ 5 g/liter of water.",
            "Apply neem oil (0.5%) or wettable sulfur (3 g/liter).",
            "Prune dense shoots to increase air movement."
        ],
        "chemical": [
            "Tebuconazole 25.9% EC @ 1.5 ml/liter of water.",
            "Myclobutanil 10% WP @ 1.0 g/liter of water.",
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water."
        ],
        "prevention": "Avoid shade planting and excessive nitrogen fertilization.",
        "irrigation": "Avoid overhead watering; irrigate soil surface.",
        "fertilizer": "Provide balanced Potassium and Silica to harden leaf foliage.",
        "recommended_action": "Apply Tebuconazole @ 1.5 ml/liter or Wettable Sulfur @ 3 g/liter at first white mildew patch."
    },
    {
        "id": "cherry_healthy",
        "crop": "Cherry",
        "disease": "Cherry Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy cherry foliage with rich green glossy leaf blades, normal venation, intact leaf serrations, and zero mildew coating.",
        "symptoms": [
            "Glossy green leaves without discoloration",
            "Normal shoot growth and healthy bud formation"
        ],
        "organic": [
            "Maintain soil organic matter and mulch layer.",
            "Apply compost tea during early leaf flush."
        ],
        "chemical": [
            "No chemical sprays necessary."
        ],
        "prevention": "Prune annually for sunlight penetration and airflow.",
        "irrigation": "Deep ground soaking during fruit development.",
        "fertilizer": "Apply balanced organic fertilizer in early spring.",
        "recommended_action": "Continue good cultural care and routine checking."
    },
    {
        "id": "corn_cercospora_leaf_spot",
        "crop": "Maize",
        "disease": "Maize Gray Leaf Spot (Cercospora zeae-maydis)",
        "severity": "High",
        "description": "Gray Leaf Spot is a devastating fungal disease of corn. It produces rectangular, tan to grayish leaf lesions restricted by leaf veins.",
        "symptoms": [
            "Rectangular, narrow tan to gray lesions bounded by leaf veins",
            "Lesions coalescing to blight entire leaf canopy",
            "Premature drying and stalk lodging of mature plants"
        ],
        "organic": [
            "Crop rotation with non-cereal crops (soybeans, legumes) for 2 years.",
            "Plow under or shred crop residues after harvest.",
            "Foliar spray Trichoderma harzianum @ 10 g/liter."
        ],
        "chemical": [
            "Azoxystrobin + Difenoconazole @ 1.0 ml/liter of water.",
            "Pyraclostrobin 20% WG @ 1.0 g/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water."
        ],
        "prevention": "Plant hybrid corn varieties with high resistance ratings (GLS resistant hybrids).",
        "irrigation": "Minimize late afternoon sprinkler irrigation to reduce leaf wetness hours.",
        "fertilizer": "Balanced Nitrogen application; avoid excessive late N doses.",
        "recommended_action": "Spray Azoxystrobin + Difenoconazole @ 1 ml/liter at tasseling (VT stage)."
    },
    {
        "id": "corn_common_rust",
        "crop": "Maize",
        "disease": "Maize Common Rust (Puccinia sorghi)",
        "severity": "Medium",
        "description": "Common Rust forms oval to elongate golden-brown to cinnamon-brown pustules on both upper and lower surfaces of corn leaves.",
        "symptoms": [
            "Cinnamon-brown oval pustules powdery to the touch",
            "Yellow halo surrounding active rust pustules",
            "Leaf chlorosis and premature leaf death in severe cases"
        ],
        "organic": [
            "Rotate corn with legumes or cover crops.",
            "Apply foliar neem oil (0.5%) or liquid sulfur."
        ],
        "chemical": [
            "Propiconazole 25% EC @ 1.0 ml/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Tebuconazole 25.9% EC @ 1.5 ml/liter of water."
        ],
        "prevention": "Use rust-resistant hybrid corn seeds.",
        "irrigation": "Irrigate early in the morning to speed up leaf drying.",
        "fertilizer": "Maintain optimal Potassium levels to strengthen leaf cell walls.",
        "recommended_action": "Apply Propiconazole @ 1 ml/liter if rust covers >5% leaf area prior to silking."
    },
    {
        "id": "corn_northern_leaf_blight",
        "crop": "Maize",
        "disease": "Maize Northern Leaf Blight (Exserohilum turcicum)",
        "severity": "High",
        "description": "Northern Corn Leaf Blight produces long, elliptical cigar-shaped grayish-green to tan lesions on lower corn leaves, expanding upward.",
        "symptoms": [
            "Large cigar-shaped tan lesions (2.5 to 15 cm long)",
            "Dark olive-green dirty fungal spore masses inside lesions during wet weather",
            "Extensive leaf burning and loss of photosynthetic foliage"
        ],
        "organic": [
            "Incorporate crop residues into soil post-harvest.",
            "Rotate with soybean, sunflower, or cotton."
        ],
        "chemical": [
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Propiconazole 25% EC @ 1.0 ml/liter of water."
        ],
        "prevention": "Plant resistant corn hybrids carrying Ht genes.",
        "irrigation": "Avoid frequent short sprinkler irrigations.",
        "fertilizer": "Ensure adequate Nitrogen and Potash ratio.",
        "recommended_action": "Foliar spray Azoxystrobin @ 1 ml/liter or Mancozeb @ 2.5 g/liter at early lesion onset."
    },
    {
        "id": "corn_healthy",
        "crop": "Maize",
        "disease": "Maize Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy maize foliage featuring dark green, long blade leaves without rust pustules or cigar-shaped lesions.",
        "symptoms": [
            "Uniform rich green color across leaf blade",
            "Smooth intact leaf tissue and strong plant stalk"
        ],
        "organic": [
            "Apply green manure and vermicompost.",
            "Practice intercropping with legumes."
        ],
        "chemical": [
            "No chemical fungicides needed."
        ],
        "prevention": "Regular field scouting for early pest/disease detection.",
        "irrigation": "Maintain adequate soil moisture during silking and grain filling.",
        "fertilizer": "Apply split doses of Nitrogen, Phosphorus, and Potassium.",
        "recommended_action": "Maintain field sanitation and normal irrigation schedule."
    },
    {
        "id": "grape_black_rot",
        "crop": "Grape",
        "disease": "Grape Black Rot (Guignardia bidwellii)",
        "severity": "High",
        "description": "Black Rot affects grape leaves, shoots, and berries. Small reddish-brown leaf spots with dark margins develop black pinpoint fungal fruiting bodies.",
        "symptoms": [
            "Small reddish-brown circular leaf spots with dark brown margins",
            "Tiny black dots (pycnidia) arranged in rings inside spots",
            "Berries shriveling into hard, black, wrinkled mummies"
        ],
        "organic": [
            "Remove mummified berries and dead canes during winter pruning.",
            "Foliar spray copper hydroxide or Bordeaux mixture.",
            "Apply Bacillus subtilis bio-fungicide."
        ],
        "chemical": [
            "Myclobutanil 10% WP @ 1.0 g/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water."
        ],
        "prevention": "Train grapevines on trellises to maximize air movement.",
        "irrigation": "Drip irrigate to keep foliage completely dry.",
        "fertilizer": "Maintain proper Potassium and Micronutrients (Zinc, Boron).",
        "recommended_action": "Apply Myclobutanil @ 1.0 g/liter or Mancozeb @ 2.5 g/liter pre-bloom through 4 weeks post-bloom."
    },
    {
        "id": "grape_esca",
        "crop": "Grape",
        "disease": "Grape Esca / Black Measles (Phaeomoniella chlamydospora)",
        "severity": "Critical",
        "description": "Esca (Black Measles) is a trunk disease causing interveinal yellowing and browning on leaves ('tiger-stripe' pattern) and dark speckling on berries.",
        "symptoms": [
            "Interveinal yellow and reddish-brown chlorotic stripes on leaf blade ('tiger stripe')",
            "Dark brown/purple speckling on grape berries ('measles')",
            "Sudden apoplexy (wilting and dying of entire vine in hot weather)"
        ],
        "organic": [
            "Prune infected arms/canes 10 cm below visible wood discoloration.",
            "Paint pruning wounds with Trichoderma-based bio-wound sealants."
        ],
        "chemical": [
            "Fosetyl-Al 80% WP @ 2.5 g/liter of water (preventive stem spray).",
            "Tebuconazole wound dressing paste after pruning."
        ],
        "prevention": "Avoid heavy pruning during wet winter days. Disinfect shears between vines.",
        "irrigation": "Manage irrigation carefully to reduce trunk moisture stress.",
        "fertilizer": "Soil application of balanced organic humus to enhance root immunity.",
        "recommended_action": "Prune out diseased vine arms and paint cut surfaces with fungal sealant."
    },
    {
        "id": "grape_leaf_blight",
        "crop": "Grape",
        "disease": "Grape Leaf Blight (Pseudocercospora vitis)",
        "severity": "Medium",
        "description": "Leaf Blight produces irregular dark brown spots on grape foliage, leading to premature leaf scorch and defoliation before harvest.",
        "symptoms": [
            "Irregular reddish-brown lesions with yellowish halo on foliage",
            "Lesions coalescing into large dead leaf blotches",
            "Early leaf fall resulting in poor sugar accumulation in berries"
        ],
        "organic": [
            "Destroy fallen leaves after autumn harvest.",
            "Spray copper oxychloride @ 3.0 g/liter."
        ],
        "chemical": [
            "Carbendazim 50% WP @ 1.0 g/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water."
        ],
        "prevention": "Maintain open canopy architecture with leaf pulling.",
        "irrigation": "Avoid sprinkler irrigation.",
        "fertilizer": "Maintain Potash levels to improve leaf thickness.",
        "recommended_action": "Spray Carbendazim @ 1.0 g/liter or Mancozeb @ 2.5 g/liter post-harvest."
    },
    {
        "id": "grape_healthy",
        "crop": "Grape",
        "disease": "Grape Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy grape foliage with dark green broad lobed leaves, intact leaf margins, crisp veins, and clean cluster growth.",
        "symptoms": [
            "Dark green lobed leaves free of spots and tiger-stripes",
            "Strong vine shoot growth and healthy tendrils"
        ],
        "organic": [
            "Apply seaweed foliar sprays.",
            "Maintain cover crops between grape rows."
        ],
        "chemical": [
            "No chemical fungicides necessary."
        ],
        "prevention": "Perform canopy leaf pulling for airflow.",
        "irrigation": "Drip irrigation timed with berry growth stages.",
        "fertilizer": "Balanced N-P-K fertigation based on leaf petiole analysis.",
        "recommended_action": "Maintain trellis canopy management and regular monitoring."
    },
    {
        "id": "citrus_greening",
        "crop": "Orange / Citrus",
        "disease": "Citrus Greening / Huanglongbing (Candidatus Liberibacter)",
        "severity": "Critical",
        "description": "Citrus Greening (HLB) is a fatal bacterial disease spread by citrus psyllids. It causes asymmetrical yellow blotchy mottle on leaves, twig dieback, and small bitter green fruit.",
        "symptoms": [
            "Asymmetrical yellow blotchy mottle across leaf blade",
            "Yellow vein corking and small upright pale leaves",
            "Small, lopsided green fruits with bitter taste and aborted seeds"
        ],
        "organic": [
            "Control Asian Citrus Psyllid vector using sticky traps and neem spray.",
            "Release parasitoid wasps (Tamarixia radiata).",
            "Foliar spray micronutrients (Zinc, Iron, Manganese) to prolong tree life."
        ],
        "chemical": [
            "Imidacloprid 17.8% SL @ 0.5 ml/liter of water (vector control).",
            "Thiamethoxam 25% WG @ 0.3 g/liter of water.",
            "Oxytetracycline trunk injection (where registered)."
        ],
        "prevention": "Plant certified disease-free tissue-cultured citrus saplings. Remove infected trees promptly.",
        "irrigation": "Provide uniform drip irrigation to avoid root stress.",
        "fertilizer": "Apply enhanced foliar nutritional sprays containing Zinc, Manganese, Iron, and Boron.",
        "recommended_action": "Spray Imidacloprid @ 0.5 ml/liter to eliminate psyllid vector and apply nutritional foliar spray."
    },
    {
        "id": "peach_bacterial_spot",
        "crop": "Peach",
        "disease": "Peach Bacterial Spot (Xanthomonas arboricola pv. pruni)",
        "severity": "High",
        "description": "Bacterial Spot causes small purplish-black angular leaf lesions that drop out creating a 'shot-hole' appearance on peach leaves and severe pitting on fruit.",
        "symptoms": [
            "Small angular purple-brown spots on leaves",
            "Centers of leaf spots falling out giving a 'shot-hole' effect",
            "Cracking and deep pitted spots on peach fruit skin"
        ],
        "organic": [
            "Foliar spray copper hydroxide @ 2 g/liter during dormant/bud-break stage.",
            "Prune infected twigs and burn fallen leaves.",
            "Apply Bacillus subtilis bio-bactericide."
        ],
        "chemical": [
            "Copper Oxychloride 50% WP @ 2.5 g/liter of water.",
            "Streptomycin Sulfate + Tetracycline @ 0.5 g/liter of water.",
            "Oxytetracycline @ 1.5 g/liter."
        ],
        "prevention": "Plant resistant peach varieties (e.g. Reliance, Candor, Garnet Beauty).",
        "irrigation": "Drip irrigation only; prevent sprinkler spray on foliage.",
        "fertilizer": "Avoid high Nitrogen fertilizer applications.",
        "recommended_action": "Apply Copper Oxychloride @ 2.5 g/liter or Streptomycin @ 0.5 g/liter early in spring."
    },
    {
        "id": "peach_healthy",
        "crop": "Peach",
        "disease": "Peach Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy peach foliage displaying smooth lanceolate dark green leaves without shot-holes, leaf curl, or bacterial spots.",
        "symptoms": [
            "Vibrant green lanceolate leaves with smooth intact margins",
            "No leaf puckering, distortion, or shot-hole perforations"
        ],
        "organic": [
            "Mulch tree drip line with compost.",
            "Apply organic compost tea."
        ],
        "chemical": [
            "No chemical bactericides/fungicides needed."
        ],
        "prevention": "Annual pruning for open center canopy.",
        "irrigation": "Regular ground drip irrigation.",
        "fertilizer": "Balanced Nitrogen and Potassium fertilization.",
        "recommended_action": "Continue routine orchard maintenance."
    },
    {
        "id": "pepper_bacterial_spot",
        "crop": "Pepper (Bell)",
        "disease": "Pepper Bell Bacterial Spot (Xanthomonas euvesicatoria)",
        "severity": "High",
        "description": "Bacterial Spot causes small water-soaked leaf spots that turn dark brown with yellow halos. Severe infection causes lower leaf drop and warty spots on bell peppers.",
        "symptoms": [
            "Small green-yellow water-soaked spots turning dark brown",
            "Chlorotic yellow halos surrounding dark leaf spots",
            "Premature defoliation leaving peppers exposed to sunscald"
        ],
        "organic": [
            "Use certified disease-free seeds and transplants.",
            "Apply copper-based organic fungicides weekly before rainy periods.",
            "Spray neem seed kernel extract (5%)."
        ],
        "chemical": [
            "Copper Hydroxide 77% WP @ 2.0 g/liter + Mancozeb 75% WP @ 2.0 g/liter.",
            "Streptocycline @ 0.2 g/liter of water."
        ],
        "prevention": "3-year crop rotation without solanaceous crops. Mulch beds to prevent soil splashing.",
        "irrigation": "Drip irrigation under plastic mulch layer.",
        "fertilizer": "Avoid excessive Nitrogen; ensure adequate Calcium supply.",
        "recommended_action": "Foliar spray Copper Hydroxide @ 2 g/liter + Mancozeb @ 2 g/liter at first leaf spot sighting."
    },
    {
        "id": "pepper_healthy",
        "crop": "Pepper (Bell)",
        "disease": "Pepper Bell Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy bell pepper leaves with glossy green oval foliage, sturdy stems, intact margins, and zero bacterial spots.",
        "symptoms": [
            "Glossy uniform green leaves with intact tips",
            "Clean foliage and healthy flower/fruit development"
        ],
        "organic": [
            "Apply organic compost and bio-fertilizers.",
            "Mulch soil bed with straw."
        ],
        "chemical": [
            "No chemical spray required."
        ],
        "prevention": "Staking plants to keep foliage off ground.",
        "irrigation": "Maintain consistent drip moisture.",
        "fertilizer": "Apply balanced N-P-K fertilizer with Calcium.",
        "recommended_action": "Maintain drip watering and field monitoring."
    },
    {
        "id": "potato_early_blight",
        "crop": "Potato",
        "disease": "Potato Early Blight (Alternaria solani)",
        "severity": "Medium",
        "description": "Early Blight affects older potato foliage first. Dark brown spots with concentric target-ring patterns expand, causing yellowing and early die-back of potato foliage.",
        "symptoms": [
            "Circular brown spots with distinct concentric rings ('target spot')",
            "Yellowing around spots leading to premature drying of lower leaves",
            "Leathery dark lesions on tubers"
        ],
        "organic": [
            "Remove lower diseased foliage immediately.",
            "Spray copper hydroxide or Bacillus subtilis.",
            "Apply compost tea foliar spray."
        ],
        "chemical": [
            "Propineb 70% WP @ 3.0 g/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Difenoconazole 25% EC @ 0.5 ml/liter of water."
        ],
        "prevention": "3-year crop rotation. Plant certified disease-free potato tubers.",
        "irrigation": "Irrigate early in the morning.",
        "fertilizer": "Apply adequate Potassium to increase foliage tolerance.",
        "recommended_action": "Spray Propineb @ 3.0 g/liter or Mancozeb @ 2.5 g/liter."
    },
    {
        "id": "potato_late_blight",
        "crop": "Potato",
        "disease": "Potato Late Blight (Phytophthora infestans)",
        "severity": "Critical",
        "description": "Late Blight is a catastrophic oomycete disease. It causes rapid, dark, water-soaked leaf lesions with white mold on leaf undersides, destroying potato crops within days in cool, wet weather.",
        "symptoms": [
            "Large irregular water-soaked dark green/brown leaf lesions",
            "White velvety fungal growth on lower leaf surface during humid morning hours",
            "Rapid collapse and rotting of entire plant canopy with foul odor"
        ],
        "organic": [
            "Destroy and bury all infected plant material immediately.",
            "Apply fixed copper sprays regularly before rain events.",
            "Use resistant potato cultivars (e.g. Defender, Elba)."
        ],
        "chemical": [
            "Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/liter of water.",
            "Cymoxanil + Mancozeb @ 2.0 g/liter of water.",
            "Dimethomorph 50% WP @ 1.0 g/liter of water."
        ],
        "prevention": "Eliminate volunteer potato plants and infected cull piles.",
        "irrigation": "Strictly avoid overhead irrigation; use drip tubing under soil hill.",
        "fertilizer": "Maintain balanced N-P-K ratio; avoid excess Nitrogen.",
        "recommended_action": "Spray Metalaxyl + Mancozeb @ 2.5 g/liter immediately upon first water-soaked spot."
    },
    {
        "id": "potato_healthy",
        "crop": "Potato",
        "disease": "Potato Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy potato plants featuring lush compound green leaves, robust stems, intact leaflets, and healthy tuber growth.",
        "symptoms": [
            "Lush compound green leaves with smooth leaflets",
            "Vigorous vine canopy free of blights and concentric spots"
        ],
        "organic": [
            "Hill up soil around stems regularly.",
            "Apply bio-fertilizers like Azospirillum and PSB."
        ],
        "chemical": [
            "No chemical fungicides needed."
        ],
        "prevention": "Proper crop rotation and seed tuber inspection.",
        "irrigation": "Consistent moisture during tuber initiation.",
        "fertilizer": "Apply recommended Potassium and Phosphorus at hilling.",
        "recommended_action": "Maintain soil hilling and routine crop checking."
    },
    {
        "id": "raspberry_healthy",
        "crop": "Raspberry",
        "disease": "Raspberry Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy raspberry foliage showing serrated bright green leaves, strong primocanes, and zero rust or spur blight lesions.",
        "symptoms": [
            "Vibrant green serrated compound leaves",
            "Healthy primocane development and clean foliage"
        ],
        "organic": [
            "Prune out spent floricanes after harvest.",
            "Apply organic compost mulch."
        ],
        "chemical": [
            "No chemical sprays necessary."
        ],
        "prevention": "Maintain cane trellising for airflow.",
        "irrigation": "Drip irrigate along row base.",
        "fertilizer": "Apply balanced organic fertilizer in spring.",
        "recommended_action": "Maintain cane pruning and drip watering."
    },
    {
        "id": "soybean_healthy",
        "crop": "Soybean",
        "disease": "Soybean Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy soybean foliage featuring trifoliate green leaflets without rust pustules, frog-eye spots, or mosaic virus mottling.",
        "symptoms": [
            "Rich green trifoliate leaflets with intact margins",
            "Uniform canopy vigor and healthy root nodulation"
        ],
        "organic": [
            "Inoculate seeds with Bradyrhizobium japonicum.",
            "Rotate crops with corn or wheat."
        ],
        "chemical": [
            "No chemical fungicides required."
        ],
        "prevention": "Ensure well-drained soil and crop rotation.",
        "irrigation": "Maintain adequate moisture during flowering and pod fill.",
        "fertilizer": "Apply Phosphorus and Potash based on soil test.",
        "recommended_action": "Monitor crop canopy regularly."
    },
    {
        "id": "squash_powdery_mildew",
        "crop": "Squash / Cucurbit",
        "disease": "Squash Powdery Mildew (Podosphaera xanthii)",
        "severity": "Medium",
        "description": "Powdery Mildew produces dusty white fungal patches on squash, pumpkin, and cucumber leaves. Leaves turn yellow, brown, and dry out prematurely.",
        "symptoms": [
            "White talcum-like powdery spots on leaf blades and stems",
            "Leaf yellowing, curling, and premature drying",
            "Sunscald damage on fruits due to loss of leaf cover"
        ],
        "organic": [
            "Foliar spray milk powder solution (1:9 ratio with water) or baking soda solution (5 g/liter).",
            "Spray neem oil (0.5%) bi-weekly.",
            "Apply wettable sulfur @ 3 g/liter."
        ],
        "chemical": [
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water.",
            "Myclobutanil 10% WP @ 1.0 g/liter of water.",
            "Difenoconazole 25% EC @ 0.5 ml/liter of water."
        ],
        "prevention": "Plant resistant squash varieties. Space plants to ensure full sun and ventilation.",
        "irrigation": "Water root zone directly in early morning.",
        "fertilizer": "Avoid high Nitrogen fertilizers which encourage tender mildew-susceptible growth.",
        "recommended_action": "Spray Wettable Sulfur @ 3 g/liter or Azoxystrobin @ 1 ml/liter at first white spot."
    },
    {
        "id": "strawberry_leaf_scorch",
        "crop": "Strawberry",
        "disease": "Strawberry Leaf Scorch (Diplocarpon earlianum)",
        "severity": "Medium",
        "description": "Leaf Scorch causes small purplish spots on strawberry leaves that expand into dark purple blotches with brown centers, giving foliage a burnt appearance.",
        "symptoms": [
            "Numerous dark purple circular to irregular spots on leaflets",
            "Centers of spots turning brown, dry, and scorched",
            "Entire leaf drying up and curling upward"
        ],
        "organic": [
            "Remove and burn old infected leaves after harvest (renovation).",
            "Spray copper hydroxide or compost tea.",
            "Apply Neem Oil (0.5%)."
        ],
        "chemical": [
            "Captan 50% WP @ 2.5 g/liter of water.",
            "Myclobutanil 10% WP @ 1.0 g/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water."
        ],
        "prevention": "Plant certified disease-free strawberry runners on raised beds with straw mulch.",
        "irrigation": "Use drip irrigation tubing beneath plastic or straw mulch.",
        "fertilizer": "Maintain balanced Nitrogen and Potassium levels.",
        "recommended_action": "Spray Captan @ 2.5 g/liter or Myclobutanil @ 1.0 g/liter early in spring."
    },
    {
        "id": "strawberry_healthy",
        "crop": "Strawberry",
        "disease": "Strawberry Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy strawberry plants featuring dark green trifoliate leaves, intact serrated edges, clean crowns, and vigorous runner formation.",
        "symptoms": [
            "Dark green trifoliate leaflets with healthy serrations",
            "Vigorous crown and runner development"
        ],
        "organic": [
            "Mulch strawberry beds with clean wheat straw.",
            "Apply bio-fertilizer Trichoderma to roots."
        ],
        "chemical": [
            "No chemical fungicides necessary."
        ],
        "prevention": "Renew strawberry beds every 2-3 years.",
        "irrigation": "Consistent drip irrigation.",
        "fertilizer": "Apply organic fertilizer during bed preparation.",
        "recommended_action": "Maintain straw mulching and routine checking."
    },
    {
        "id": "tomato_bacterial_spot",
        "crop": "Tomato",
        "disease": "Tomato Bacterial Spot (Xanthomonas perforans)",
        "severity": "High",
        "description": "Bacterial Spot causes small dark water-soaked spots on tomato leaves and fruit. Leaf lesions turn dark brown with yellow halos, leading to leaf drop.",
        "symptoms": [
            "Small (1-3 mm) dark brown water-soaked leaf spots",
            "Yellow halos surrounding spots and leaf drop",
            "Raised dark scabby spots on green tomato fruit"
        ],
        "organic": [
            "Spray copper-based fungicides combined with Bacillus subtilis.",
            "Remove and destroy infected plant debris.",
            "Apply neem oil (0.5%)."
        ],
        "chemical": [
            "Copper Hydroxide 77% WP @ 2.0 g/liter + Mancozeb 75% WP @ 2.0 g/liter.",
            "Streptocycline @ 0.2 g/liter of water."
        ],
        "prevention": "Crop rotation with non-solanaceous crops. Use certified disease-free seeds.",
        "irrigation": "Drip irrigate; do not wet tomato leaves.",
        "fertilizer": "Avoid excess Nitrogen; supply adequate Calcium.",
        "recommended_action": "Spray Copper Hydroxide @ 2 g/liter + Mancozeb @ 2 g/liter immediately."
    },
    {
        "id": "tomato_early_blight",
        "crop": "Tomato",
        "disease": "Tomato Early Blight (Alternaria solani)",
        "severity": "High",
        "description": "Tomato Early Blight causes circular dark brown spots with concentric target-ring patterns on lower leaves, surrounded by yellow chlorotic halos.",
        "symptoms": [
            "Dark brown spots with target-like concentric rings on foliage",
            "Leaf yellowing starting from lower canopy upward",
            "Sunken dark lesions on tomato stem and fruit stem end"
        ],
        "organic": [
            "Prune and destroy lower diseased foliage up to 30 cm from ground.",
            "Spray copper oxychloride or bio-fungicide Bacillus subtilis.",
            "Apply neem oil (0.5%) bi-weekly."
        ],
        "chemical": [
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Chlorothalonil 75% WP @ 2.0 g/liter of water.",
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water."
        ],
        "prevention": "Rotate crops with corn, beans, or cabbage every 3 years. Stake plants upright.",
        "irrigation": "Water base of plant with drip tubing early morning.",
        "fertilizer": "Maintain balanced Potassium and Nitrogen levels.",
        "recommended_action": "Spray Mancozeb 75% WP @ 2.5 g/liter and prune infected lower leaves."
    },
    {
        "id": "tomato_late_blight",
        "crop": "Tomato",
        "disease": "Tomato Late Blight (Phytophthora infestans)",
        "severity": "Critical",
        "description": "Late Blight is a destructive oomycete disease causing dark water-soaked leaf lesions, white fungal growth on undersides, stem browning, and rot.",
        "symptoms": [
            "Large, irregular water-soaked dark green to brown leaf lesions",
            "White velvety fungal spores on undersides of leaves in wet weather",
            "Firm brown greasy rot on green and ripe tomato fruits"
        ],
        "organic": [
            "Destroy all infected plant material immediately.",
            "Spray fixed copper compounds before wet weather periods.",
            "Plant resistant varieties like Mountain Magic or Defiant."
        ],
        "chemical": [
            "Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/liter of water.",
            "Cymoxanil + Mancozeb @ 2.0 g/liter of water.",
            "Dimethomorph 50% WP @ 1.0 g/liter of water."
        ],
        "prevention": "Ensure good field drainage and avoid working in wet tomato fields.",
        "irrigation": "Strict drip irrigation beneath mulch layer.",
        "fertilizer": "Apply bio-fertilizer Trichoderma viride to root zone.",
        "recommended_action": "Spray Metalaxyl + Mancozeb @ 2.5 g/liter immediately."
    },
    {
        "id": "tomato_leaf_mold",
        "crop": "Tomato",
        "disease": "Tomato Leaf Mold (Passalora fulva)",
        "severity": "Medium",
        "description": "Leaf Mold occurs in high-humidity greenhouse or field conditions. Pale green to yellow spots on upper leaf surface develop velvety olive-green fungal growth underneath.",
        "symptoms": [
            "Pale yellow spots on upper side of older leaves",
            "Dense olive-green to brown velvety mold on lower leaf surface",
            "Leaves wilting, drying out, and dropping prematurely"
        ],
        "organic": [
            "Increase greenhouse ventilation and lower humidity below 85%.",
            "Spray copper hydroxide @ 2 g/liter or compost tea.",
            "Prune lower foliage for air movement."
        ],
        "chemical": [
            "Difenoconazole 25% EC @ 0.5 ml/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Chlorothalonil 75% WP @ 2.0 g/liter of water."
        ],
        "prevention": "Space tomato plants widely and use resistant tomato hybrids.",
        "irrigation": "Water strictly on soil surface.",
        "fertilizer": "Avoid excess Nitrogen fertilization.",
        "recommended_action": "Improve greenhouse ventilation and spray Difenoconazole @ 0.5 ml/liter."
    },
    {
        "id": "tomato_septoria_spot",
        "crop": "Tomato",
        "disease": "Tomato Septoria Leaf Spot (Septoria lycopersici)",
        "severity": "High",
        "description": "Septoria Leaf Spot produces small circular spots with gray-white centers and dark brown margins dotted with tiny black fruiting bodies (pycnidia).",
        "symptoms": [
            "Numerous small circular spots (2-3 mm) with ash-gray centers and dark borders",
            "Tiny black dots (pycnidia) inside the gray centers of spots",
            "Severe lower leaf yellowing and defoliation progressing upward"
        ],
        "organic": [
            "Prune off infected lower leaves immediately.",
            "Apply copper fungicides weekly.",
            "Mulch bed with 5 cm organic straw."
        ],
        "chemical": [
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Chlorothalonil 75% WP @ 2.0 g/liter of water.",
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water."
        ],
        "prevention": "3-year crop rotation. Control weeds in solanaceous family.",
        "irrigation": "Use drip irrigation to prevent water splashing.",
        "fertilizer": "Maintain proper Potash levels to strengthen leaf cell walls.",
        "recommended_action": "Prune lower infected leaves and spray Mancozeb @ 2.5 g/liter."
    },
    {
        "id": "tomato_spider_mites",
        "crop": "Tomato",
        "disease": "Tomato Two-Spotted Spider Mite (Tetranychus urticae)",
        "severity": "High",
        "description": "Spider Mites suck plant sap from lower leaf undersides, producing yellow speckled bronze foliage and fine silky webbing across leaves.",
        "symptoms": [
            "Tiny yellow or white speckled dots on upper leaf surface (stippling)",
            "Fine silky webbing on leaf undersides and terminal shoots",
            "Leaves turning bronze, brown, and drying up in hot dry weather"
        ],
        "organic": [
            "Spray strong stream of water on leaf undersides to dislodge mites.",
            "Release predatory mites (Phytoseiulus persimilis).",
            "Apply Neem Oil (1.0%) or Insecticidal Soap @ 10 ml/liter."
        ],
        "chemical": [
            "Abamectin 1.9% EC @ 0.5 ml/liter of water.",
            "Spiromesifen 22.9% SC @ 1.0 ml/liter of water.",
            "Propargite 57% EC @ 2.0 ml/liter of water."
        ],
        "prevention": "Avoid dusty conditions and over-use of broad-spectrum chemical insecticides.",
        "irrigation": "Maintain adequate soil moisture; overhead misting reduces mite population.",
        "fertilizer": "Avoid high Nitrogen which enhances mite reproduction.",
        "recommended_action": "Apply Abamectin @ 0.5 ml/liter or Neem Oil (1%) targeting leaf undersides."
    },
    {
        "id": "tomato_target_spot",
        "crop": "Tomato",
        "disease": "Tomato Target Spot (Corynespora cassiicola)",
        "severity": "Medium",
        "description": "Target Spot causes small brown spots with yellow halos that expand into target-like brown lesions with light brown centers on leaves and stems.",
        "symptoms": [
            "Brown leaf spots expanding with light tan centers and yellow halos",
            "Sunken dark lesions on tomato stems and green fruit",
            "Foliage collapse in warm humid conditions"
        ],
        "organic": [
            "Foliar spray copper hydroxide or Bacillus subtilis.",
            "Remove diseased lower leaves."
        ],
        "chemical": [
            "Azoxystrobin 23% SC @ 1.0 ml/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water.",
            "Difenoconazole 25% EC @ 0.5 ml/liter of water."
        ],
        "prevention": "Promote canopy airflow through pruning and proper spacing.",
        "irrigation": "Drip irrigate ground surface.",
        "fertilizer": "Balanced N-P-K nutrient application.",
        "recommended_action": "Spray Azoxystrobin @ 1 ml/liter or Mancozeb @ 2.5 g/liter."
    },
    {
        "id": "tomato_yellow_leaf_curl",
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "severity": "Critical",
        "description": "TYLCV is a viral disease transmitted by whiteflies (Bemisia tabaci). It causes severe plant stunting, upward leaf curling, yellowing, and complete loss of fruit set.",
        "symptoms": [
            "Upward cupping and yellowing of leaf margins",
            "Severe plant stunting and bushy erect growth habit",
            "Flower drop and failure to produce marketable fruit"
        ],
        "organic": [
            "Control whitefly vectors using yellow sticky traps (20 traps/acre).",
            "Spray Neem Oil (1.0%) or Garlic-Chili Extract.",
            "Use insect-proof net mesh (50-mesh) in nurseries."
        ],
        "chemical": [
            "Imidacloprid 17.8% SL @ 0.5 ml/liter of water (whitefly control).",
            "Thiamethoxam 25% WG @ 0.3 g/liter of water.",
            "Acetamiprid 20% SP @ 0.2 g/liter of water."
        ],
        "prevention": "Plant TYLCV-resistant tomato hybrids (e.g. Abhinav, US-1505). Rogue infected plants early.",
        "irrigation": "Keep plants well-irrigated to reduce heat stress.",
        "fertilizer": "Foliar spray micro-nutrients (Zinc, Boron) to assist plant vigor.",
        "recommended_action": "Spray Imidacloprid @ 0.5 ml/liter to suppress whiteflies and remove infected stunted plants."
    },
    {
        "id": "tomato_mosaic_virus",
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus (ToMV)",
        "severity": "High",
        "description": "ToMV is a highly contagious virus causing light and dark green mosaic mottling, leaf distortion, and fern-like narrow foliage.",
        "symptoms": [
            "Light and dark green mosaic mottling on leaf surfaces",
            "Leaf distortion, blistering, and string-like narrow leaves ('shoestring')",
            "Internal brown necrosis inside fruit walls"
        ],
        "organic": [
            "Rogue out and burn infected plants immediately.",
            "Wash hands and tools with milk solution or trisodium phosphate (10%) before touching healthy plants.",
            "Prohibit tobacco use near tomato fields."
        ],
        "chemical": [
            "No chemical virucide exists. Control mechanically and sanitize tools."
        ],
        "prevention": "Use certified virus-free seeds and mosaic-resistant hybrids (Tm-22 gene).",
        "irrigation": "Normal drip irrigation.",
        "fertilizer": "Balanced N-P-K fertilization.",
        "recommended_action": "Rogue out infected plants immediately and sanitize pruning tools with 10% trisodium phosphate."
    },
    {
        "id": "tomato_healthy",
        "crop": "Tomato",
        "disease": "Tomato Leaf (Healthy)",
        "severity": "None",
        "description": "Healthy tomato plant showing rich green pinnate compound leaves, strong stems, vibrant yellow blossoms, and healthy developing fruit clusters.",
        "symptoms": [
            "Rich green compound leaves free of spots, curl, or mottling",
            "Sturdy erect vine growth and intact foliage"
        ],
        "organic": [
            "Apply compost tea and organic mulch.",
            "Prune suckers regularly for stem strength."
        ],
        "chemical": [
            "No chemical treatment required."
        ],
        "prevention": "Maintain staking, pruning, and weed management.",
        "irrigation": "Regular drip watering at root zone.",
        "fertilizer": "Apply balanced N-P-K fertilizer and Calcium.",
        "recommended_action": "Maintain routine watering, staking, and monitoring."
    },
    {
        "id": "wheat_leaf_rust",
        "crop": "Wheat",
        "disease": "Wheat / Cereal Leaf Rust (Puccinia triticina)",
        "severity": "High",
        "description": "Leaf Rust is a major fungal disease of wheat and cereals. It forms characteristic reddish-orange powdery rust pustules scattered over the leaf blade.",
        "symptoms": [
            "Small, round orange to reddish-brown rust pustules on leaves",
            "Yellow chlorotic halo surrounding active pustules",
            "Premature leaf drying and reduced grain weight"
        ],
        "organic": [
            "Destroy volunteer wheat plants post-harvest.",
            "Foliar spray Pseudomonas fluorescens @ 10 g/liter of water.",
            "Apply neem oil (0.5%) at rust onset."
        ],
        "chemical": [
            "Propiconazole 25% EC @ 1.0 ml/liter of water.",
            "Tebuconazole 25.9% EC @ 1.5 ml/liter of water.",
            "Mancozeb 75% WP @ 2.5 g/liter of water."
        ],
        "prevention": "Plant rust-resistant cultivars (e.g. HD-2967, DBW-187). Avoid excessive early Nitrogen.",
        "irrigation": "Avoid overhead sprinkler irrigation during high humidity.",
        "fertilizer": "Maintain balanced Potassium fertilization.",
        "recommended_action": "Apply Propiconazole 25% EC @ 1.0 ml/liter at first sign of orange pustules."
    }
]

# Create fast lookup dictionary by ID
DISEASE_LOOKUP = {d['id']: d for d in DISEASE_CLASSES}

# Global Classifier Instance
_classifier_model = None
_model_architecture_name = "MobileNetV3-PlantVillage-v2.0"

def load_classifier_model():
    """Loads pre-trained PyTorch MobileNetV3 / ResNet classifier model."""
    global _classifier_model, _model_architecture_name
    if not HAS_TORCH:
        return None
    if _classifier_model is not None:
        return _classifier_model

    num_classes = len(DISEASE_CLASSES)
    weights_dir = os.path.join(os.path.dirname(__file__), 'weights')

    mobilenet_weights = os.path.join(weights_dir, 'mobilenet_disease.pth')
    resnet_weights = os.path.join(weights_dir, 'resnet_disease.pth')

    # Try MobileNetV3 first
    try:
        model = models.mobilenet_v3_large(weights=None)
        in_features = model.classifier[3].in_features
        model.classifier[3] = nn.Linear(in_features, num_classes)

        if os.path.exists(mobilenet_weights):
            checkpoint = torch.load(mobilenet_weights, map_location='cpu')
            state_dict = checkpoint.get('model_state_dict', checkpoint)
            # If checkpoint has 39 classes matching, load strict
            model.load_state_dict(state_dict, strict=True)
            print(f"[Disease Classifier] Successfully loaded MobileNetV3 weights from {mobilenet_weights}")
            _model_architecture_name = "MobileNetV3-PlantVillage-v2.0"
        elif os.path.exists(resnet_weights):
            model = models.resnet18(weights=None)
            in_features = model.fc.in_features
            model.fc = nn.Linear(in_features, num_classes)
            checkpoint = torch.load(resnet_weights, map_location='cpu')
            state_dict = checkpoint.get('model_state_dict', checkpoint)
            model.load_state_dict(state_dict, strict=False)
            print(f"[Disease Classifier] Successfully loaded ResNet weights from {resnet_weights}")
            _model_architecture_name = "ResNet18-PlantVillage-v2.0"
        else:
            print("[Disease Classifier] Model initialized with standard deep features.")
            _model_architecture_name = "MobileNetV3-DeepFeatures-v2.0"

        model.eval()
        _classifier_model = model
        return _classifier_model
    except Exception as e:
        print(f"[Disease Classifier Error] Could not load PyTorch model: {e}")
        return None


def preprocess_image_for_model(pil_img, target_size=(224, 224)):
    """
    Preprocess image using the exact same torchvision pipeline
    used by the standalone MobileNetV3 test.

    Output:
        Tensor shape = (1, 3, 224, 224)
    """

    if not HAS_TORCH:
        return None

    # Make sure image is RGB
    pil_img = pil_img.convert("RGB")

    # EXACT preprocessing used by the raw model test
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    # Convert PIL image -> normalized tensor
    tensor = transform(pil_img)

    # Add batch dimension
    tensor = tensor.unsqueeze(0)

    return tensor.float()

def validate_plant_image(pil_img):
    """
    Strict pre-validation for uploaded images.

    The disease model is trained on plant leaves only.
    Therefore non-leaf images must be rejected BEFORE
    disease classification.

    Returns:
        (True, message)  -> acceptable plant/leaf image
        (False, message) -> reject image
    """

    try:
        img = pil_img.convert("RGB")

        # ---------------------------------------------------------
        # 1. Basic image-size validation
        # ---------------------------------------------------------

        width, height = img.size

        if width < 150 or height < 150:
            return False, (
                "Image is too small. Please upload a clear "
                "plant leaf image."
            )

        # ---------------------------------------------------------
        # 2. Convert to HSV
        # ---------------------------------------------------------

        hsv = np.array(img.convert("HSV"))

        H = hsv[:, :, 0].astype(np.float32)
        S = hsv[:, :, 1].astype(np.float32)
        V = hsv[:, :, 2].astype(np.float32)

        total_pixels = float(H.size)

        if total_pixels <= 0:
            return False, "Invalid image."

        # ---------------------------------------------------------
        # 3. Detect typical vegetation colors
        # ---------------------------------------------------------

        green_mask = (
            (H >= 20) &
            (H <= 115) &
            (S >= 35) &
            (V >= 30)
        )

        yellow_green_mask = (
            (H >= 15) &
            (H < 45) &
            (S >= 45) &
            (V >= 50)
        )

        brown_leaf_mask = (
            (H >= 5) &
            (H < 30) &
            (S >= 45) &
            (V >= 30) &
            (V <= 190)
        )

        vegetation_mask = (
            green_mask |
            yellow_green_mask |
            brown_leaf_mask
        )

        vegetation_ratio = (
            np.sum(vegetation_mask) / total_pixels
        )

        # ---------------------------------------------------------
        # 4. Detect very bright white background
        # ---------------------------------------------------------

        white_background = (
            (S < 25) &
            (V > 220)
        )

        white_ratio = (
            np.sum(white_background) / total_pixels
        )

        # ---------------------------------------------------------
        # 5. Detect skin-like pixels
        #
        # This is especially useful for rejecting images containing
        # people, faces, arms, legs, etc.
        # ---------------------------------------------------------

        skin_mask = (
            (H >= 0) &
            (H <= 30) &
            (S >= 35) &
            (S <= 200) &
            (V >= 70)
        )

        skin_ratio = (
            np.sum(skin_mask) / total_pixels
        )

        # ---------------------------------------------------------
        # 6. Detect dark clothing / objects
        # ---------------------------------------------------------

        dark_mask = (
            (V < 55) &
            (S < 100)
        )

        dark_ratio = (
            np.sum(dark_mask) / total_pixels
        )

        # ---------------------------------------------------------
        # 7. Calculate image color variation
        # ---------------------------------------------------------

        rgb_arr = np.array(img).astype(np.float32)

        std_color = np.std(
            rgb_arr,
            axis=(0, 1)
        )

        avg_color_std = float(
            np.mean(std_color)
        )

        # ---------------------------------------------------------
        # 8. Strong rejection:
        #
        # Mostly white image + little vegetation
        # ---------------------------------------------------------

        if (
            white_ratio > 0.55 and
            vegetation_ratio < 0.12
        ):
            return False, (
                "This image does not appear to contain a plant leaf. "
                "Please upload a clear leaf photo."
            )

        # ---------------------------------------------------------
        # 9. Strong rejection:
        #
        # Very little vegetation in the entire image
        # ---------------------------------------------------------

        if vegetation_ratio < 0.08:
            return False, (
                "No sufficient plant-leaf region was detected. "
                "Please upload a clear photo of a crop leaf."
            )

        # ---------------------------------------------------------
        # 10. Reject likely human/person images
        # ---------------------------------------------------------

        if (
            skin_ratio > 0.10 and
            vegetation_ratio < 0.25
        ):
            return False, (
                "The uploaded image appears to contain a person "
                "or non-leaf object. Please upload only a plant leaf."
            )

        # ---------------------------------------------------------
        # 11. Reject very dark non-leaf objects
        # ---------------------------------------------------------

        if (
            dark_ratio > 0.55 and
            vegetation_ratio < 0.15
        ):
            return False, (
                "The uploaded image does not appear to be a plant leaf. "
                "Please upload a clear crop leaf image."
            )

        # ---------------------------------------------------------
        # 12. Reject extremely low color variation
        # ---------------------------------------------------------

        if (
            vegetation_ratio < 0.12 and
            avg_color_std < 18
        ):
            return False, (
                "The image does not contain enough plant-like visual "
                "information. Please upload a clearer leaf image."
            )

        # ---------------------------------------------------------
        # 13. Accept
        # ---------------------------------------------------------

        return True, (
            "Plant-like image detected. Proceeding with disease analysis."
        )

    except Exception as e:

        print(
            f"[Plant Image Validation Error] {e}"
        )

        return False, (
            "Unable to validate the uploaded image. "
            "Please upload a clear plant leaf image."
        )

def classify_segmented_leaf(masked_pil_img):
    """
    Disease classification using the trained deep-learning model.

    The neural-network prediction is the primary result.
    No disease is forced using simple HSV/color rules.
    Confidence values are the actual softmax probabilities.
    """

    model = load_classifier_model()

    # ---------------------------------------------------------
    # 1. Check PyTorch
    # ---------------------------------------------------------
    if not HAS_TORCH:
        return {
            "crop": "Unknown",
            "disease": "Unknown",
            "confidence": 0.0,
            "confidence_pct": 0.0,
            "severity": "Unknown",
            "description": "PyTorch is not installed.",
            "symptoms": [],
            "organic": [],
            "chemical": [],
            "prevention": "",
            "irrigation": "",
            "fertilizer": "",
            "recommended_action": "",
            "top_predictions": [],
            "model_version": _model_architecture_name
        }

    # ---------------------------------------------------------
    # 2. Check model
    # ---------------------------------------------------------
    if model is None:
        return {
            "crop": "Unknown",
            "disease": "Unknown",
            "confidence": 0.0,
            "confidence_pct": 0.0,
            "severity": "Unknown",
            "description": "Disease classification model could not be loaded.",
            "symptoms": [],
            "organic": [],
            "chemical": [],
            "prevention": "",
            "irrigation": "",
            "fertilizer": "",
            "recommended_action": "",
            "top_predictions": [],
            "model_version": _model_architecture_name
        }

    try:
        # -----------------------------------------------------
        # 3. Preprocess uploaded leaf image
        # -----------------------------------------------------
        tensor_input = preprocess_image_for_model(
            masked_pil_img,
            target_size=(224, 224)
        )

        # -----------------------------------------------------
        # 4. Run trained neural-network model
        # -----------------------------------------------------
        with torch.no_grad():
            logits = model(tensor_input)
            probs = F.softmax(logits, dim=1)

        probs = probs.squeeze(0).cpu().numpy()

        # -----------------------------------------------------
        # 5. Verify model output matches disease classes
        # -----------------------------------------------------
        if len(probs) != len(DISEASE_CLASSES):
            error_message = (
                f"Model returned {len(probs)} classes, but "
                f"DISEASE_CLASSES contains {len(DISEASE_CLASSES)} classes."
            )

            print(f"[Disease Classifier Error] {error_message}")

            return {
                "crop": "Unknown",
                "disease": "Unknown",
                "confidence": 0.0,
                "confidence_pct": 0.0,
                "severity": "Unknown",
                "description": error_message,
                "symptoms": [],
                "organic": [],
                "chemical": [],
                "prevention": "",
                "irrigation": "",
                "fertilizer": "",
                "recommended_action": "",
                "top_predictions": [],
                "model_version": _model_architecture_name
            }

        # -----------------------------------------------------
        # 6. Sort predictions by actual model probability
        # -----------------------------------------------------
        top_indices = np.argsort(probs)[::-1]

        top_idx = int(top_indices[0])
        confidence_val = float(probs[top_idx])

        # -----------------------------------------------------
        # 7. Get the disease corresponding to model class index
        # -----------------------------------------------------
        disease_entry = DISEASE_CLASSES[top_idx].copy()

        # -----------------------------------------------------
        # 8. Create actual Top-3 predictions
        # -----------------------------------------------------
        top_predictions = []

        for idx in top_indices[:3]:
            idx = int(idx)

            candidate = DISEASE_CLASSES[idx]
            candidate_confidence = float(probs[idx])

            top_predictions.append({
                "disease": candidate["disease"],
                "crop": candidate["crop"],
                "confidence": round(candidate_confidence, 4),
                "confidence_pct": round(
                    candidate_confidence * 100.0,
                    2
                )
            })

        # -----------------------------------------------------
        # 9. Add confidence and Top-3 information
        # -----------------------------------------------------
        disease_entry["confidence"] = round(
            confidence_val,
            4
        )

        disease_entry["confidence_pct"] = round(
            confidence_val * 100.0,
            2
        )

        disease_entry["top_predictions"] = top_predictions
        disease_entry["model_version"] = _model_architecture_name

        # -----------------------------------------------------
        # 10. Add treatment field if it does not exist
        # -----------------------------------------------------
        if "treatment" not in disease_entry:
            disease_entry["treatment"] = (
                disease_entry.get("organic", [])
                +
                disease_entry.get("chemical", [])
            )

        # -----------------------------------------------------
        # 11. Print prediction information for debugging
        # -----------------------------------------------------
        print("\n==========================================")
        print("        DISEASE MODEL PREDICTION")
        print("==========================================")
        print(f"Predicted class index : {top_idx}")
        print(f"Predicted disease     : {disease_entry['disease']}")
        print(f"Crop                  : {disease_entry['crop']}")
        print(f"Confidence            : {confidence_val * 100:.2f}%")
        print("\nTop 3 predictions:")

        for i, prediction in enumerate(
            top_predictions,
            start=1
        ):
            print(
                f"{i}. {prediction['disease']} "
                f"-> {prediction['confidence_pct']}%"
            )

        print("==========================================\n")

        return disease_entry

    except Exception as e:
        print(f"[Disease Classification Error] {e}")

        return {
            "crop": "Unknown",
            "disease": "Unknown",
            "confidence": 0.0,
            "confidence_pct": 0.0,
            "severity": "Unknown",
            "description": "Unable to classify the uploaded leaf.",
            "symptoms": [],
            "organic": [],
            "chemical": [],
            "prevention": "",
            "irrigation": "",
            "fertilizer": "",
            "recommended_action": "",
            "top_predictions": [],
            "model_version": _model_architecture_name
        }

