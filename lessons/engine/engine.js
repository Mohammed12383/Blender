/* Motion-graphics engine: deterministic timeline (seek(t) -> frame), reading-paced text, sprites from Blender renders. */
(function () {
  const W = 1280, H = 720, FPS = 24, TR = 0.6;
  const WPS = 2.3; // words per second a student can comfortably read
  let VO_WPS = 1.95; // narration mode: estimated text-to-speech words per second (Arabic)
  const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
  const E = {
    lin: (t) => t,
    out: (t) => 1 - Math.pow(1 - t, 3),
    inout: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    back: (t) => { const c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
    spring: (t) => (t >= 1 ? 1 : 1 - Math.exp(-7 * t) * Math.cos(11 * t)),
    bounce: (t) => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375; return n * (t -= 2.625 / d) * t + 0.984375; },
  };
  // {display|spoken}: show one thing, say another.  {x|} = silent, {|x} = spoken only
  const VOX = /\{([^{}|]*)\|([^{}]*)\}/g;
  const dispText = (s) => String(s).replace(VOX, '$1');
  const UNIT = (re, to) => [new RegExp('(\\d)\\s*' + re + '(?![\\w²³/])', 'g'), '$1 ' + to];
  const VO_RULES = [
    // physics: numbers with units (most specific first)
    UNIT('m/s²', 'متر لكل ثانية تربيع'), UNIT('km/h', 'كيلومتر في الساعة'), UNIT('kg/m³', 'كيلوجرام لكل متر مكعب'), UNIT('N/kg', 'نيوتن لكل كيلوجرام'), UNIT('N/m²', 'نيوتن لكل متر مربع'),
    UNIT('N/cm²', 'نيوتن لكل سنتيمتر مربع'), UNIT('N/cm', 'نيوتن لكل سنتيمتر'), UNIT('N/m', 'نيوتن لكل متر'), UNIT('N m', 'نيوتن متر'), UNIT('N cm', 'نيوتن سنتيمتر'), UNIT('J/s', 'جول لكل ثانية'),
    UNIT('cm²', 'سنتيمتر مربع'), UNIT('m²', 'متر مربع'), UNIT('m³', 'متر مكعب'), UNIT('kΩ', 'كيلو أوم'), UNIT('MΩ', 'ميجا أوم'), UNIT('Ω', 'أوم'), UNIT('MPa', 'ميجا باسكال'), UNIT('Pa', 'باسكال'),
    UNIT('kW', 'كيلوواط'), UNIT('MW', 'ميجاواط'), UNIT('W', 'واط'), UNIT('kJ', 'كيلوجول'), UNIT('MJ', 'ميجاجول'), UNIT('J', 'جول'), UNIT('kN', 'كيلونيوتن'), UNIT('N', 'نيوتن'),
    UNIT('kg', 'كيلوجرام'), UNIT('km', 'كيلومتر'), UNIT('Bq', 'بيكريل'), UNIT('A', 'أمبير'), UNIT('V', 'فولت'), UNIT('C', 'كولوم'), UNIT('g', 'جي'), UNIT('s', 'ثانية'),
    [/\[\[sup:([^\]]+)\]\]/g, (m, x) => ' أس ' + x.replace(/[−-]/, 'سالب ')], [/\[\[sub:([^\]]+)\]\]/g, '$1'], [/\[\[nuc:([^:\]]+):([^:\]]+):([^\]]+)\]\]/g, '$3 $1'],
    [/(\d)\s+×\s+(?=\d)/g, '$1 ضرب '], [/(\d)\s+[−-]\s+(?=\d)/g, '$1 ناقص '], [/≈/g, ' يساوي تقريبًا '], [/Δ/g, 'التغير في '], [/Σ/g, 'مجموع '], [/✔/g, ''], [/\$/g, ''],
    [/C6H12O6 \+ 6O2 → 6CO2 \+ 6H2O/g, 'جلوكوز زائد أكسجين، يعطي ثاني أكسيد الكربون وماءً وطاقة'],
    [/HCO3[−-]?/g, 'البيكربونات'], [/\bCO2\b|CO₂/g, 'ثاني أكسيد الكربون'], [/\bO2\b/g, 'الأكسجين'], [/\bpH\s+الدم/g, 'الرقم الهيدروجيني للدم'], [/\bpH\b/g, 'الرقم الهيدروجيني'],
    [/\bDNA\b/g, 'دي إن إيه'], [/\bHIV\b/g, 'إتش آي في'], [/\bAIDS\b/g, 'إيدز'], [/\bCOPD\b/g, 'سي أو بي دي'], [/\bSTIs\b/g, ''],
    [/(\d)\s*µm/g, '$1 ميكرومتر'], [/µm/g, 'ميكرومتر'], [/(\d)\s*mm\b/g, '$1 مليمتر'], [/(\d)\s*m\b/g, '$1 متر'], [/Ω/g, ' أوم'], [/\bmm\b/g, 'مليمتر'], [/(\d)\s*cm\b/g, '$1 سنتيمتر'],
    [/(\d)\s*mL\b/g, '$1 مليلتر'], [/\bmL\b/g, 'مليلتر'], [/(\d)\s*m²/g, '$1 متر مربع'], [/(\d)\s*L\b/g, '$1 لتر'], [/\(L\)/g, '(لتر)'], [/\bmm\/min\b/g, 'مليمتر في الدقيقة'],
    [/\s*°C/g, ' درجة سيليزية'], [/(\d)\s*°/g, '$1 درجة'], [/−\s*(\d)/g, 'سالب $1'],
    [/(\d+(?:\.\d+)?)\s*%/g, '$1 بالمئة'], [/(\d)\s*×(?!\s*\d)/g, '$1 مرة'], [/×\s*(\d+)/g, '$1 مرة'], [/\s*×\s*/g, ' ضرب '], [/≠/g, ' لا يساوي '], [/÷/g, ' مقسومًا على '],
    [/(\d+)\s*–\s*(\d+)/g, 'من $1 إلى $2'], [/(\d)\u200f?-(\d)/g, '$1، $2'],
    [/\b2n\b/g, 'اثنين إن'], [/\(n\)/g, '(إن)'], [/\bn\b/g, 'إن'],
    [/\s*[←→⟵⟶]\s*/g, '، ثم '], [/\s+\/\s+/g, ' أو '], [/=/g, ' يساوي '], [/\s\+\s/g, ' زائد '], [/[·•]/g, '، '], [/\s+—\s+/g, '، '], [/—/g, ''],
    [/[«»"“”]/g, ''], [/…/g, ''], [/\(\s*\)/g, ''],
  ];
  // ───────────── chemistry narration: formulas → Arabic names (used when the lesson id starts with "chem") ─────────────
  const SUBD = '₀₁₂₃₄₅₆₇₈₉', SUPD = '⁰¹²³⁴⁵⁶⁷⁸⁹';
  const unsub = (x) => x.replace(/[₀-₉]/g, (c) => String(SUBD.indexOf(c))).replace(/[⁰¹²³⁴-⁹]/g, (c) => String(SUPD.indexOf(c)));
  const FNAME = {
    'H₂O': 'الماء', 'H₂': 'الهيدروجين', 'O₂': 'الأكسجين', 'N₂': 'النيتروجين', 'Cl₂': 'الكلور', 'Br₂': 'البروم', 'CO₂': 'ثاني أكسيد الكربون', 'CO': 'أحادي أكسيد الكربون',
    'SO₂': 'ثنائي أكسيد الكبريت', 'SO₃': 'ثالث أكسيد الكبريت', 'NO₂': 'ثنائي أكسيد النيتروجين', 'NH₃': 'الأمونيا', 'HCl': 'حمض الهيدروكلوريك', 'HBr': 'بروميد الهيدروجين', 'H₂SO₄': 'حمض الكبريتيك', 'H₃PO₄': 'حمض الفوسفوريك',
    'NaOH': 'هيدروكسيد الصوديوم', 'KOH': 'هيدروكسيد البوتاسيوم', 'LiOH': 'هيدروكسيد الليثيوم', 'RbOH': 'هيدروكسيد الروبيديوم', 'Ca(OH)₂': 'هيدروكسيد الكالسيوم', 'Mg(OH)₂': 'هيدروكسيد الماغنيسيوم',
    'CuSO₄': 'كبريتات النحاس', 'ZnSO₄': 'كبريتات الخارصين', 'FeSO₄': 'كبريتات الحديد', 'MgSO₄': 'كبريتات الماغنيسيوم', 'K₂SO₄': 'كبريتات البوتاسيوم', 'Na₂SO₄': 'كبريتات الصوديوم', '(NH₄)₂SO₄': 'كبريتات الأمونيوم',
    'CuSO₄·5H₂O': 'كبريتات النحاس المميهة', 'MgSO₄·7H₂O': 'كبريتات الماغنيسيوم المميهة', 'Fe₂O₃·xH₂O': 'أكسيد الحديد الثلاثي المائي',
    'AgNO₃': 'نترات الفضة', 'Cu(NO₃)₂': 'نترات النحاس', 'Mg(NO₃)₂': 'نترات الماغنيسيوم', 'Al(NO₃)₃': 'نترات الألومنيوم', 'CaCO₃': 'كربونات الكالسيوم', 'Na₂CO₃': 'كربونات الصوديوم', 'K₂CO₃': 'كربونات البوتاسيوم',
    'Li₂CO₃': 'كربونات الليثيوم', 'CuCO₃': 'كربونات النحاس', 'NaHCO₃': 'كربونات الصوديوم الهيدروجينية', 'CaO': 'أكسيد الكالسيوم', 'SiO₂': 'ثنائي أكسيد السيليكون', 'CaSiO₃': 'سيليكات الكالسيوم',
    'Fe₂O₃': 'أكسيد الحديد الثلاثي', 'FeO': 'أكسيد الحديد الثنائي', 'Al₂O₃': 'أكسيد الألومنيوم', 'MgO': 'أكسيد الماغنيسيوم', 'CuO': 'أكسيد النحاس', 'ZnO': 'أكسيد الخارصين', 'PbO': 'أكسيد الرصاص', 'SnO₂': 'أكسيد القصدير',
    'XO': 'أكسيد إكس', 'V₂O₅': 'أكسيد الفناديوم', 'TiCl₄': 'كلوريد التيتانيوم', 'NaCl': 'كلوريد الصوديوم', 'MgCl₂': 'كلوريد الماغنيسيوم', 'ZnCl₂': 'كلوريد الخارصين', 'AlCl₃': 'كلوريد الألومنيوم', 'CaCl₂': 'كلوريد الكالسيوم',
    'NH₄Cl': 'كلوريد الأمونيوم', 'KBr': 'بروميد البوتاسيوم', 'NaI': 'يوديد الصوديوم', 'ZnS': 'كبريتيد الخارصين', 'PbS': 'كبريتيد الرصاص', 'FeS': 'كبريتيد الحديد', 'CuFeS₂': 'كبريتيد الحديد والنحاس',
    'CH₄': 'الميثان', 'C₂H₆': 'الإيثان', 'C₃H₈': 'البروبان', 'C₄H₁₀': 'البيوتان', 'C₅H₁₂': 'البنتان', 'C₆H₁₄': 'الهكسان', 'C₈H₁₈': 'الأوكتان', 'C₁₀H₂₂': 'الديكان',
    'C₂H₄': 'الإيثين', 'C₃H₆': 'البروبين', 'C₄H₈': 'البيوتين', 'C₅H₁₀': 'البنتين', 'C₆H₁₂': 'الهكسين', 'C₂H₅OH': 'الإيثانول', 'C₂H₄Br₂': 'ثنائي برومو إيثان', 'C₃H₆Br₂': 'ثنائي برومو بروبان',
    'C₆H₁₂O₆': 'الجلوكوز', 'CₙH₂ₙ₊₂': 'سي إن إتش اثنين إن زائد اثنين', 'CₙH₂ₙ': 'سي إن إتش اثنين إن', 'CₙH₂ₙ₊₁OH': 'سي إن إتش اثنين إن زائد واحد، أو إتش',
  };
  const ENAME = { Fe: 'الحديد', Cu: 'النحاس', Zn: 'الخارصين', Mg: 'الماغنيسيوم', Na: 'الصوديوم', Li: 'الليثيوم', Ca: 'الكالسيوم', Al: 'الألومنيوم', Ag: 'الفضة', Au: 'الذهب', Pb: 'الرصاص', Sn: 'القصدير',
    Cr: 'الكروم', Ni: 'النيكل', Ti: 'التيتانيوم', Pt: 'البلاتين', Co: 'الكوبالت', Mn: 'المنغنيز', Rb: 'الروبيديوم', Cs: 'السيزيوم', Fr: 'الفرانسيوم', Cl: 'الكلور', Br: 'البروم', He: 'الهيليوم', Si: 'السيليكون', Rh: 'الروديوم' };
  const ION = { 'Cu²⁺': 'أيون النحاس الثنائي', 'Fe²⁺': 'أيون الحديد الثنائي', 'Fe³⁺': 'أيون الحديد الثلاثي', 'Zn²⁺': 'أيون الخارصين', 'Mg²⁺': 'أيون الماغنيسيوم', 'Ag⁺': 'أيون الفضة', 'Na⁺': 'أيون الصوديوم', 'K⁺': 'أيون البوتاسيوم',
    'Li⁺': 'أيون الليثيوم', 'Cl⁻': 'أيون الكلوريد', 'OH⁻': 'أيون الهيدروكسيد', 'O²⁻': 'أيون الأكسيد', 'Cr³⁺': 'أيون الكروم الثلاثي', 'Co²⁺': 'أيون الكوبالت الثنائي', 'MnO₄⁻': 'أيون البرمنجنات',
    'CrO₄²⁻': 'أيون الكرومات', 'Cr₂O₇²⁻': 'أيون الدايكرومات', 'H⁺': 'أيون الهيدروجين', 'Al³⁺': 'أيون الألومنيوم', 'Y²⁺': 'أيون واي', 'X²⁺': 'أيون إكس' };
  const ORD = { I: 'الأولى', II: 'الثانية', III: 'الثالثة', IV: 'الرابعة', V: 'الخامسة', VI: 'السادسة', VII: 'السابعة', VIII: 'الثامنة' };
  const EONE = { K: 'البوتاسيوم', C: 'الكربون', H: 'الهيدروجين', O: 'الأكسجين', S: 'الكبريت', P: 'الفوسفور', F: 'الفلور', N: 'النيتروجين', X: 'إكس', Y: 'واي' };
  const LET = { H: 'إتش', C: 'سي', O: 'أو', N: 'إن', S: 'إس', P: 'بي', K: 'كيه', F: 'إف', I: 'آي', B: 'بي', U: 'يو', X: 'إكس', Y: 'واي', V: 'في', W: 'دبليو' };
  const spell = (f) => unsub(f).replace(/([A-Z][a-z]?)(\d*)/g, (m, el, n) => ' ' + (LET[el] || ENAME[el] || el) + (n ? ' ' + n : '')).trim();
  const esc = (x) => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const NB = '(?<![A-Za-z0-9₀-₉)])', NA = '(?![A-Za-z0-9₀-₉(⁺⁻²³])';
  const byLen = (o) => Object.keys(o).sort((a, b) => b.length - a.length);
  const VARW = { n: 'عدد مولات', m: 'كتلة', M: 'الكتلة المولية لـِ', V: 'حجم', c: 'تركيز' }, VARS = { n: 'عدد المولات', m: 'الكتلة', M: 'الكتلة المولية', V: 'الحجم', c: 'التركيز' };
  const COUNTW = /(?:ذرة|ذرات|ذرتا|ذرتي|جزيء|جزيئات|جزيئي|جزيئا|مول|أيونات|أيوني|أيونا)\s*$/;
  const art = (name, o, str) => (COUNTW.test(str.slice(Math.max(0, o - 12), o)) ? name.replace(/^ال/, '') : name);
  const unwrapVar = (t) => {
    let out = '', i = 0;
    const re = /(?<![A-Za-z])(Mr|Ar|n|m|M|V|c)\(/g; let mm;
    while ((mm = re.exec(t))) {
      let d = 1, j = mm.index + mm[0].length;
      for (; j < t.length && d; j++) { if (t[j] === '(') d++; else if (t[j] === ')') d--; }
      if (d) continue;
      out += t.slice(i, mm.index) + mm[1] + ' ' + t.slice(mm.index + mm[0].length, j - 1) + ' '; i = j; re.lastIndex = j;
    }
    return out + t.slice(i);
  };
  const CRANGE = (a, b) => 'من ' + a + ' إلى ' + b + (+b > 10 ? ' ذرة كربون' : ' ذرات كربون');
  const CHEM_RULES = [
    [/(بـ\s*)?−?CH₂−?/g, (m, b) => (b ? ' بمجموعة' : ' مجموعة') + ' سي إتش اثنين '], [/\bDNA\b/g, 'دي إن إيه'], [/\bLPG\b/g, 'إل بي جي'], [/بـ\s+(?=\*?[\u0621-\u064A])/g, 'ب'],
    [/C(\d+)\s*[–-]\s*C(\d+)/g, (m, a, b) => CRANGE(a, b)], [/>\s*C(\d+)/g, 'أكثر من $1 ذرة كربون'], [/\bC(\d+)\b/g, '$1 ذرة كربون'],
    [/(?<![\d.])(\d),(\d)-\s*/g, '$1 $2 '],
    [/(?<=[A-Za-z0-9₀-₉)\]⁺⁻²³])\((?:s|l|g|aq)\)/g, ''], [/(?<![A-Za-z0-9₀-₉\/])L(?![A-Za-z0-9₀-₉\/])/g, 'لتر'], [/(\+[^⟵،.؛:=$]*?)\s*⟵\s*(?![*\s]*(?:لا\s|يصدأ|\$))/g, '$1 يعطي '], [/[\s\S]*/, (t) => unwrapVar(t)],
    [/(?<![A-Za-z0-9₀-₉])([nmMVc])\s+(?=\d*[A-Z])/g, (m, v) => VARW[v] + ' '], [/(?<![A-Za-z0-9₀-₉])([nmMVc])(?=\s*[=÷×)$]|\s*$)/g, (m, v) => VARS[v]],
    [/(\d) (?=\d{3}(?!\d))/g, '$1'], [/([\u0621-\u064A)])\s*×\s*(?=\d)/g, '$1 ضرب '], [/\s+:\s+/g, ' إلى '], [/(\d)\s*:\s*(\d)/g, '$1 إلى $2'], [/\s*[→⟶←]\s*/g, ' يعطي '], [/\s*⇌\s*/g, ' يعطي '],
    [/\s*\(\s*VII\s*\)/g, ' السباعي'], [/\s*\(\s*VI\s*\)/g, ' السداسي'], [/\s*\(\s*IV\s*\)/g, ' الرباعي'], [/\s*\(\s*V\s*\)/g, ' الخماسي'], [/\s*\(\s*III\s*\)/g, ' الثلاثي'], [/\s*\(\s*II\s*\)/g, ' الثنائي'],
    [/10([⁰¹²³⁴-⁹⁻]+)/g, (m, e) => '10 أس ' + unsub(e.replace('⁻', 'سالب ')).replace('سالب ', 'سالب ')],
    [/(\d)\s*g\/mol\b/g, '$1 جرام لكل مول'], [/g\/mol\b/g, 'جرام لكل مول'], [/(\d)\s*mol\/L\b/g, '$1 مول لكل لتر'], [/mol\/L\b/g, 'مول لكل لتر'], [/(\d)\s*g\/L\b/g, '$1 جرام لكل لتر'], [/g\/L\b/g, 'جرام لكل لتر'],
    [/(\d)\s*mL\/mol\b/g, '$1 مليلتر لكل مول'], [/(\d)\s*L\/mol\b/g, '$1 لتر لكل مول'], [/L\/mol\b/g, 'لتر لكل مول'], [/(\d)\s*kg\b/g, '$1 كيلوجرام'], [/(\d)\s*g\b/g, '$1 جرام'], [/(\d)\s*mol\b/g, '$1 مول'], [/\bmol\b/g, 'مول'],
    [/(\d)\s*cm³/g, '$1 سنتيمتر مكعب'], [/(\d)\s*dm³/g, '$1 لتر'], [/(\d)\s*atm\b/g, '$1 ضغط جوي'], [/(\d)\s*mm\b/g, '$1 مليمتر'], [/و\.ك\.ذ/g, 'وحدة كتلة ذرية'], [/\bMr\b/g, 'إم آر'], [/\bAr\b/g, 'إيه آر'], [/\bNₐ/g, 'إن إيه'],
    [/\b(I|II|III|IV|V|VI|VII|VIII)\s+و\s*(I|II|III|IV|V|VI|VII|VIII)\b(?!\))/g, (m, a, b) => ORD[a] + ' و' + ORD[b]],
    [/(?<![(A-Za-z])\b(I|II|III|IV|VII|VIII)\b(?!\s*\))/g, (m, a) => ORD[a]],
    [/C=C/g, 'الرابطة الثنائية بين ذرتي الكربون'], [/C−C/g, 'الرابطة الأحادية بين ذرتي الكربون'], [/(?<=\b[A-Z][a-z]?)\s*>\s*(?=[A-Z][a-z]?\b)/g, ' أنشط من '], [/(?<=\b[A-Z][a-z]?)\s*<\s*(?=[A-Z][a-z]?\b)/g, ' أقل نشاطًا من '], [/\s*>\s*/g, ' أكبر من '], [/\s*<\s*/g, ' أقل من '],
    [new RegExp('(?<![A-Za-z0-9₀-₉)])(\\d+)(' + byLen(ION).map(esc).join('|') + ')', 'g'), (m, k, i) => k + ' ' + ION[i].replace(/^أيون/, 'أيونات')],
    [new RegExp(NB + '(' + byLen(ION).map(esc).join('|') + ')', 'g'), (m) => ION[m]],
    [new RegExp(NB + '(\\d*)(' + byLen(FNAME).map(esc).join('|') + ')' + NA, 'g'), (m, k, f, o, str) => (k ? k + ' ' + FNAME[f].replace(/^ال/, '') : art(FNAME[f], o, str))],
    [new RegExp('(' + Object.values(ENAME).join('|') + ')\\s*\\(?(' + Object.keys(ENAME).join('|') + ')\\)?' + NA, 'g'), '$1'],
    [new RegExp('(?<![A-Za-z₀-₉)])(\\d*)(' + Object.keys(ENAME).join('|') + ')' + NA, 'g'), (m, k, e, o, str) => (k ? k + ' ' + ENAME[e].replace(/^ال/, '') : art(ENAME[e], o, str))],
    [/(?<![A-Za-z₀-₉)°\-])(\d*)([KCHOSPFNXY])(?![A-Za-z0-9₀-₉(⁺⁻²³=−])/g, (m, k, e, o, str) => (k ? k + ' ' + EONE[e].replace(/^ال/, '') : art(EONE[e], o, str))],
    [new RegExp(NB + '(\\d*)((?:\\(?(?:[A-Z][a-z]?[₀-₉ₙ₊]*)+\\)?[₀-₉]*){2,}|(?:[A-Z][a-z]?[₀-₉]+)+)' + NA, 'g'), (m, k, f) => (k ? k + ' ' : '') + spell(f)],
    [/−([A-Z])/g, '$1'], [/لـِ\s*ال/g, 'لل'], [/(أيونات|أيوني|أيونا|أيون)\s+أيون\s+/g, '$1 '], [/لـِ\s*/g, 'ل'], [/([\u0621-\u064A])-(\d)/g, '$1 $2'], 
    [/(?<!\S)([وبل]?)((?:\S+\s){0,3}\S+)\s+\2(?![^\s،.؛:؟!])/g, '$1$2'], [/(?<!\S)لل(\S+)\s+ال\1(?![^\s،.؛:؟!])/g, 'لل$1'], [/(?<!\S)([^\sاو]\S+)\s+ال\1(?![^\s،.؛:؟!])/g, '$1'], [/الرابطة الرابطة/g, 'الرابطة'],
  ];
  let CHEM = false;
  const sayText = (s) => {
    let t = String(s).replace(VOX, '$2').replace(/\[\[#[0-9a-fA-F]{3,6}\]\]/g, ' ').replace(/[*^]/g, '').replace(/\n/g, ' ');
    if (CHEM) for (const [re, to] of CHEM_RULES) t = t.replace(re, to);
    for (const [re, to] of VO_RULES) t = t.replace(re, to);
    return t.replace(/\s+([،.؛:؟!])/g, '$1').replace(/([،.])\s*\1+/g, '$1').replace(/\s+/g, ' ').trim();
  };
  const nWords = (s) => String(s).split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
  const voDur = (say) => nWords(say) / VO_WPS + 0.35;
  const h = (tag, cls, html, st) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = typeof html === 'string' && html.indexOf('|') >= 0 ? dispText(html) : html; if (st) Object.assign(e.style, st); return e; };
  let seedv = 7;
  const rnd = () => { seedv |= 0; seedv = (seedv + 0x6d2b79f5) | 0; let t = Math.imul(seedv ^ (seedv >>> 15), 1 | seedv); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

  const THEMES = {
    blood: { g1: '#2b0614', g2: '#8e1330', g3: '#ff5a6e', acc: '#ffd23f', k1: '#b0123a', k2: '#1d5fd1', deco: 'cells' },
    lungs: { g1: '#062a3d', g2: '#0e7490', g3: '#5eead4', acc: '#ffe27a', k1: '#0e7490', k2: '#d62828', deco: 'bubbles' },
    plant: { g1: '#0f2e12', g2: '#2f7d32', g3: '#b5e655', acc: '#ffe066', k1: '#2e7d32', k2: '#c2185b', deco: 'pollen' },
    human: { g1: '#1e0b3a', g2: '#6d28d9', g3: '#f472b6', acc: '#ffd23f', k1: '#7c3aed', k2: '#db2777', deco: 'cells' },
    bioreview: { g1: '#0b1a4a', g2: '#3730a3', g3: '#22d3ee', acc: '#ffd23f', k1: '#4338ca', k2: '#d62828', deco: 'cells' },
    electric: { g1: '#0a1033', g2: '#1e3a8a', g3: '#38bdf8', acc: '#ffd23f', k1: '#2563eb', k2: '#e11d48', deco: 'sparks' },
    circuit: { g1: '#052e2b', g2: '#0f766e', g3: '#34d399', acc: '#ffd23f', k1: '#0f766e', k2: '#e11d48', deco: 'sparks' },
    danger: { g1: '#2a0a0a', g2: '#9a3412', g3: '#fbbf24', acc: '#fff3b0', k1: '#c2410c', k2: '#b91c1c', deco: 'sparks' },
    force: { g1: '#0c1a3d', g2: '#4338ca', g3: '#f472b6', acc: '#ffd23f', k1: '#4f46e5', k2: '#e11d48', deco: 'stars' },
    energy: { g1: '#1c1302', g2: '#b45309', g3: '#facc15', acc: '#fff3b0', k1: '#c2410c', k2: '#1d4ed8', deco: 'embers' },
    pressure: { g1: '#031b33', g2: '#0369a1', g3: '#7dd3fc', acc: '#ffe27a', k1: '#0369a1', k2: '#e11d48', deco: 'bubbles' },
    nuclear: { g1: '#04140c', g2: '#166534', g3: '#a3e635', acc: '#fde047', k1: '#15803d', k2: '#dc2626', deco: 'atoms' },
    phyreview: { g1: '#120a3a', g2: '#4c1d95', g3: '#22d3ee', acc: '#ffd23f', k1: '#6d28d9', k2: '#e11d48', deco: 'atoms' },
    metals: { g1: '#0d1b2a', g2: '#415a77', g3: '#e0b97a', acc: '#ffd23f', k1: '#1b4965', k2: '#c1121f', deco: 'atoms' },
    furnace: { g1: '#2b0f05', g2: '#9d4c1c', g3: '#ffb347', acc: '#ffe066', k1: '#9a3412', k2: '#1d4ed8', deco: 'embers' },
    quant: { g1: '#14003a', g2: '#3a0ca3', g3: '#4cc9f0', acc: '#ffd23f', k1: '#3a0ca3', k2: '#d62828', deco: 'bubbles' },
    organic: { g1: '#062014', g2: '#1b6b45', g3: '#f4a261', acc: '#ffe066', k1: '#1b6b45', k2: '#c2185b', deco: 'atoms' },
    chemreview: { g1: '#1b0a2e', g2: '#6a1b9a', g3: '#00b4d8', acc: '#ffd23f', k1: '#6a1b9a', k2: '#d62828', deco: 'bubbles' },
    space: { g1: '#150d52', g2: '#4b2394', g3: '#c2397a', acc: '#ffd23f', k1: '#c2185b', k2: '#d62828', deco: 'stars' },
    lava: { g1: '#2a0a1e', g2: '#8c1c13', g3: '#ff7a18', acc: '#ffd23f', k1: '#c2410c', k2: '#b91c1c', deco: 'embers' },
    rock: { g1: '#2d1a10', g2: '#7a4a21', g3: '#d89b4a', acc: '#ffe08a', k1: '#9a3412', k2: '#b91c1c', deco: 'embers' },
    desert: { g1: '#6b2d0c', g2: '#d9822b', g3: '#ffd27a', acc: '#fff3b0', k1: '#b45309', k2: '#b91c1c', deco: 'dust' },
    river: { g1: '#06465c', g2: '#0f8fa8', g3: '#7fe0c6', acc: '#ffe27a', k1: '#0b6e99', k2: '#d62828', deco: 'bubbles' },
    sea: { g1: '#07204f', g2: '#0b5db0', g3: '#3fc1d6', acc: '#ffe27a', k1: '#0a5ea8', k2: '#d62828', deco: 'bubbles' },
    sky: { g1: '#0c3d7a', g2: '#3d8fd6', g3: '#bfe6ff', acc: '#ffe27a', k1: '#0b5ea8', k2: '#d62828', deco: 'bubbles' },
    islam: { g1: '#042f2e', g2: '#0c6b5b', g3: '#1fa387', acc: '#f4c542', k1: '#0b7a62', k2: '#b3261e', deco: 'stars8' },
    night: { g1: '#0b1030', g2: '#1d2a6b', g3: '#4b3fa0', acc: '#f4c542', k1: '#4338ca', k2: '#b3261e', deco: 'stars8' },
    review: { g1: '#1a0b45', g2: '#5a1fa0', g3: '#e0529c', acc: '#ffd23f', k1: '#7c1fa8', k2: '#d62828', deco: 'stars' },
  };

  // ───────────── assets (3D renders from Blender) ─────────────
  const ASSET = { man: {}, bm: {}, base: '../assets/' };
  async function loadManifest() { try { ASSET.man = await (await fetch(ASSET.base + 'manifest.json')).json(); } catch (e) { ASSET.man = {}; } try { ASSET.anc = await (await fetch(ASSET.base + 'anchors.json')).json(); } catch (e) { ASSET.anc = {}; } }
  const frameUrl = (m, i) => ASSET.base + m.d + '/' + String(i).padStart(3, '0') + '.' + (m.ext || 'png');
  async function loadLoop(name) {
    const m = ASSET.man[name];
    if (!m || m.t !== 'l' || ASSET.bm[name]) return;
    const out = new Array(m.n);
    await Promise.all(Array.from({ length: m.n }, async (_, i) => { const r = await fetch(frameUrl(m, i)); out[i] = await createImageBitmap(await r.blob()); }));
    ASSET.bm[name] = out;
  }
  function unloadLoop(name) { const a = ASSET.bm[name]; if (a) { a.forEach((b) => b.close && b.close()); delete ASSET.bm[name]; } }
  async function loadStill(name) {
    const m = ASSET.man[name];
    if (!m || m.t !== 's' || m._img) return;
    const im = new Image(); im.src = ASSET.base + m.f; try { await im.decode(); } catch (e) {} m._img = im;
  }
  function sprite(name, o = {}) {
    const m = ASSET.man[name];
    const el = h('div', 'sp' + (o.flat ? ' flat' : ''));
    let w = o.w, hh = o.h;
    const ar = m && m.w ? m.w / m.h : 1;
    if (w && !hh) hh = w / ar; else if (hh && !w) w = hh * ar; else if (!w && !hh) { hh = 300; w = hh * ar; }
    el.style.width = w + 'px'; el.style.height = hh + 'px';
    el.style.left = (o.x || 0) + 'px'; el.style.top = (o.y || 0) + 'px';
    el._w = w; el._h = hh;
    if (!m) { el.innerHTML = '<div style="width:100%;height:100%;border-radius:24px;background:rgba(255,255,255,.25);border:4px dashed #fff;color:#fff;display:flex;align-items:center;justify-content:center;font:700 22px Cairo;text-align:center;direction:ltr">' + name + '</div>'; }
    else if (m.t === 's') { const im = new Image(); im.src = ASSET.base + m.f; el.appendChild(im); }
    else { const c = document.createElement('canvas'); c.width = m.w; c.height = m.h; el.appendChild(c); el._loop = { name, m, ctx: c.getContext('2d'), last: -1, off: o.off || 0 }; }
    if (o.flip) el.dataset.flip = '1';
    return el;
  }
  function tickSprite(el, lt) {
    const L = el._loop; if (!L) return;
    const a = ASSET.bm[L.name]; if (!a) return;
    const f = Math.floor((lt + L.off) * L.m.fps) % L.m.n; const fi = f < 0 ? f + L.m.n : f;
    if (fi !== L.last) { L.ctx.clearRect(0, 0, L.m.w, L.m.h); L.ctx.drawImage(a[fi], 0, 0); L.last = fi; }
  }

  // ───────────── rich text (karaoke reading guide) ─────────────
  const UNITPAIR = /(?<![\w.])(\d{1,3}(?: \d{3})+(?:\.\d+)?|\d[\d.,]*)\s(g\/mol|mol\/L|g\/L|L\/mol|mL\/mol|cm³|mL|kg|mol|g|L)(?![\w\/³])/g;
  function rich(src) {
    if (CHEM) src = String(src).split('$').map((seg, i) => (i % 2 ? seg : seg.replace(UNITPAIR, '$$$1 $2$$'))).join('$');
    let out = '', key = 0, red = 0;
    const toks = String(src).split(/(\*|\^|\n|\$)/);
    let firstInSeg = true, math = 0;
    const mk = (w) => w.replace(/\[\[sup:([^\]]+)\]\]/g, '<sup>$1</sup>').replace(/\[\[sub:([^\]]+)\]\]/g, '<sub>$1</sub>')
      .replace(/\[\[nuc:([^:\]]+):([^:\]]+):([^\]]+)\]\]/g, '<span class="nucw"><span class="nuc"><i>$1</i><i>$2</i></span>$3</span>');
    for (const t of toks) {
      if (t === '$') { out += math ? '</span>' : '<span class="math">'; math ^= 1; continue; }
      if (t === '*') { out += key ? '</b>' : '<b class="k">'; key ^= 1; continue; }
      if (t === '^') { out += red ? '</b>' : '<b class="r">'; red ^= 1; continue; }
      if (t === '\n') { out += '<br>'; continue; }
      const words = t.split(/\s+/).filter(Boolean);
      const lead = /^\s/.test(t), trail = /\s$/.test(t);
      words.forEach((w, i) => { const m = /^\[\[(#[0-9a-fA-F]{3,6})\]\]$/.exec(w); out += (i > 0 || lead ? ' ' : '') + (m ? '<i class="dot" style="background:' + m[1] + '"></i>' : '<span class="w">' + (!math && /^(?:\([A-Z][A-Za-z₀-₉]*\)[₀-₉]|[A-Z][A-Za-z₀-₉()]*[⁰¹²³⁴-⁹]*[⁺⁻])/.test(w) ? mk(w).replace(/^(.*?)([،.؛:؟!]*)$/, '<span class="math">$1</span>$2') : mk(w)) + '</span>'); });
      if (trail && words.length) out += ' ';
      else if (!words.length && /\s/.test(t)) out += ' ';
    }
    return out;
  }
  class Txt {
    constructor(src, o = {}) {
      this.el = h('div', 'txt' + (o.cls ? ' ' + o.cls : ''), rich(dispText(src)));
      this.spans = Array.from(this.el.querySelectorAll('.w'));
      this.n = this.spans.length; this.cur = 0; this.at = 0;
      const pad = o.pad == null ? 0.45 : o.pad;
      this.say = o.say != null ? o.say : sayText(src);
      if (ENGINE.vo) { this.wps = VO_WPS; this.dur = nWords(this.say) / VO_WPS + pad; this.kr = this.n / Math.max(0.3, this.dur - pad); }
      else { this.wps = o.wps || WPS; this.dur = this.n / this.wps + pad; this.kr = this.wps; }
      if (o.noKaraoke) { this.spans.forEach((s) => s.classList.add('rd')); this.cur = this.n; this.fixed = true; }
    }
    update(lt) {
      if (this.fixed) return;
      const c = lt < 0 ? 0 : Math.min(this.n, Math.floor(lt * this.kr) + 1);
      if (c === this.cur) return;
      const a = Math.min(c, this.cur), b = Math.max(c, this.cur);
      for (let i = a; i < b; i++) this.spans[i].classList[i < c ? 'add' : 'remove']('rd');
      this.cur = c;
    }
  }

  // ───────────── items (animated elements) ─────────────
  class Item {
    constructor(el, o = {}) {
      this.el = el; this.at = o.at || 0; this.kind = o.kind || 'pop'; this.dur = o.dur || 0.5;
      this.idle = o.idle ? [].concat(o.idle) : []; this.s0 = o.s || 1; this.rot0 = o.rot || 0; this.x0 = o.dx || 0; this.y0 = o.dy || 0;
      this.out = o.out || null; this.last = ''; this.ph = o.ph == null ? rnd() * 6.28 : o.ph; this.flip = el.dataset.flip === '1' ? -1 : 1;
      this.extra = o.extra || null;
    }
    update(lt) {
      const p = clamp((lt - this.at) / this.dur);
      let dx = this.x0, dy = this.y0, s = this.s0, r = this.rot0, op = 1;
      switch (this.kind) {
        case 'pop': s *= 0.35 + 0.65 * E.back(p); op = clamp(p * 5); break;
        case 'grow': s *= 0.2 + 0.8 * E.out(p); op = clamp(p * 4); break;
        case 'wipe': op = clamp(p * 4); this.el.style.clipPath = p >= 1 ? '' : 'inset(0 0 0 ' + ((1 - E.out(p)) * 100).toFixed(1) + '%)'; break;
        case 'slide': dx += (1 - E.out(p)) * 160; op = clamp(p * 3); break;
        case 'slideL': dx -= (1 - E.out(p)) * 160; op = clamp(p * 3); break;
        case 'up': dy += (1 - E.out(p)) * 70; op = clamp(p * 3); break;
        case 'down': dy -= (1 - E.out(p)) * 70; op = clamp(p * 3); break;
        case 'drop': dy -= (1 - E.bounce(p)) * 260; op = clamp(p * 6); break;
        case 'zoom': s *= 1 + 0.7 * (1 - E.out(p)); op = clamp(p * 2.5); break;
        case 'spring': s *= 0.2 + 0.8 * E.spring(p); op = clamp(p * 6); break;
        case 'fade': op = p; break;
        case 'none': op = lt >= this.at ? 1 : 0; break;
      }
      if (this.out) { const q = clamp((lt - this.out.at) / (this.out.dur || 0.4)); if (q > 0) { op *= 1 - q; if (this.out.kind === 'down') dy += q * 60; else s *= 1 - 0.2 * q; } }
      for (const i of this.idle) {
        const a = i.a == null ? 6 : i.a, sp = i.s == null ? 1.6 : i.s, t = lt * sp + this.ph;
        if (i.t === 'float') dy += Math.sin(t) * a; else if (i.t === 'sway') r += Math.sin(t) * a;
        else if (i.t === 'breathe') { s *= 1 + Math.sin(t) * a; } else if (i.t === 'spin') r += lt * a;
        else if (i.t === 'bob') { dy += Math.abs(Math.sin(t)) * -a; } else if (i.t === 'shake') { dx += Math.sin(lt * 40) * a * (i.on ? i.on(lt) : 1); dy += Math.cos(lt * 33) * a * 0.6 * (i.on ? i.on(lt) : 1); }
        else if (i.t === 'drift') { dx += Math.sin(t) * a; dy += Math.cos(t * 0.7) * a * 0.5; }
        else if (i.t === 'squash') { const k = Math.sin(t) * a; s *= 1 + k; }
      }
      if (this.extra) { const ex = this.extra(lt); if (ex) { dx += ex.dx || 0; dy += ex.dy || 0; s *= ex.s == null ? 1 : ex.s; r += ex.r || 0; op *= ex.op == null ? 1 : ex.op; } }
      const key = (lt < this.at && this.kind !== 'none' ? 'h' : dx.toFixed(1) + dy.toFixed(1) + s.toFixed(3) + r.toFixed(2) + op.toFixed(2));
      if (key === this.last) return; this.last = key;
      const st = this.el.style;
      if (lt < this.at && this.kind !== 'none') { st.opacity = 0; st.visibility = 'hidden'; return; }
      st.visibility = 'visible'; st.opacity = op;
      st.transform = 'translate3d(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px,0) rotate(' + r.toFixed(2) + 'deg) scale(' + (s * this.flip).toFixed(3) + ',' + s.toFixed(3) + ')';
    }
  }

  // ───────────── scene container ─────────────
  class Scene {
    constructor(spec, L) {
      this.spec = spec; this.L = L; this.th = THEMES[spec.theme || L.theme] || THEMES.space;
      this.root = h('div', 'scene'); this.items = []; this.txts = []; this.cues = []; this.ups = []; this.sprites = []; this.loops = new Set();
      this.cur = 0.2; this.dur = 4; this.fits = []; this.vo = []; this.shift = 0;
    }
    add(el, o = {}) { if (!el.parentNode) this.root.appendChild(el); const it = new Item(el, o); this.items.push(it); if (el._loop) { this.sprites.push(el); this.loops.add(el._loop.name); } return it; }
    sp(name, o = {}, io = {}) { const el = sprite(name, o); const it = this.add(el, Object.assign({ kind: 'pop' }, io)); return it; }
    txt(src, o = {}) { const t = new Txt(src, o); if (o.at != null) t.at = o.at; this.txts.push(t); if (ENGINE.vo && (o.speak || (!o.noKaraoke && o.speak !== false)) && nWords(t.say)) this.vo.push(t); return t; }
    // narration that has no karaoke text of its own (table rows, chips, answers...). Returns its duration.
    voAdd(at, text, ns = false) { if (!ENGINE.vo) return 0; const say = sayText(text); if (!nWords(say)) return 0; const v = { at, say, dur: voDur(say), ns }; this.vo.push(v); return v.dur; }
    cue(t, name, g = 1, r = null, ns = false) { this.cues.push({ t, n: name, g, r: r == null ? 0.94 + rnd() * 0.12 : r, ns }); }
    hdr(kicker, title, at = 0.1) {
      if (!kicker && !title) return;
      const d = h('div', 'hdr');
      if (kicker) d.appendChild(h('div', 'kick', kicker));
      if (title) d.appendChild(h('div', 'ttl', title));
      const it = this.add(d, { at, kind: 'slide', dur: 0.5 }); it.noShift = true;
      this.cue(at, 'swish', 0.7, null, true);
      return d;
    }
    update(lt) {
      const sh = this.shift;
      for (const it of this.items) it.update(it.noShift ? lt : lt - sh);
      for (const t of this.txts) t.update(lt - sh - t.at);
      for (const s of this.sprites) tickSprite(s, lt);
      for (const u of this.ups) u(lt - sh);
    }
    // font-size search so that `el` content fits `maxH` at width already set on it
    fit(el, maxH, max = 40, min = 20) {
      let lo = min, hi = max;
      while (hi - lo > 0.5) { const mid = (lo + hi) / 2; el.style.fontSize = mid + 'px'; if (Math.max(el.offsetHeight, el.scrollHeight) <= maxH + 1) lo = mid; else hi = mid; }
      el.style.fontSize = lo + 'px';
      return lo;
    }
  }

  // ───────────── background ─────────────
  const BG = { decos: [] };
  function buildBg(th) {
    const bg = document.getElementById('bg'); bg.innerHTML = '';
    const stage = document.getElementById('stage');
    const set = (k, v) => stage.style.setProperty(k, v);
    set('--g1', th.g1); set('--g2', th.g2); set('--g3', th.g3); set('--acc', th.acc); set('--chip', th.acc); set('--k1', th.k1); set('--k2', th.k2);
    BG.decos = []; seedv = 11;
    const blobs = [[0.85, 0.2, 560, th.g3], [0.1, 0.85, 640, th.g2], [0.5, 0.5, 420, th.acc]];
    blobs.forEach(([x, y, s, c], i) => {
      const d = h('div', 'deco', '', { width: s + 'px', height: s + 'px', borderRadius: '50%', left: (x * W - s / 2) + 'px', top: (y * H - s / 2) + 'px', background: 'radial-gradient(circle,' + c + '55 0%,transparent 68%)' });
      bg.appendChild(d); BG.decos.push({ d, x: 0, y: 0, ax: 60, ay: 40, sp: 0.15 + i * 0.05, ph: i * 2, rot: 0, base: '' });
    });
    const n = 26;
    for (let i = 0; i < n; i++) {
      const s = 6 + rnd() * 26, x = rnd() * W, y = rnd() * H;
      let st = { width: s + 'px', height: s + 'px', left: x + 'px', top: y + 'px', opacity: 0.1 + rnd() * 0.22, background: '#fff' };
      if (th.deco === 'stars8') { st.clipPath = 'polygon(50% 0,61% 22%,85% 15%,78% 39%,100% 50%,78% 61%,85% 85%,61% 78%,50% 100%,39% 78%,15% 85%,22% 61%,0 50%,22% 39%,15% 15%,39% 22%)'; st.width = st.height = (14 + rnd() * 34) + 'px'; st.background = '#f4c542'; st.opacity = 0.08 + rnd() * 0.16; }
      else if (th.deco === 'stars') { st.borderRadius = '50%'; }
      else if (th.deco === 'bubbles') { st.borderRadius = '50%'; st.background = 'transparent'; st.border = '3px solid rgba(255,255,255,.5)'; }
      else if (th.deco === 'embers') { st.borderRadius = '50%'; st.background = '#ffd27a'; }
      else if (th.deco === 'dust') { st.borderRadius = '50%'; st.background = '#fff2c9'; }
      else if (th.deco === 'cells') { const z = 18 + rnd() * 46; st.width = st.height = z + 'px'; st.borderRadius = '50%'; st.background = 'radial-gradient(circle at 50% 50%, rgba(255,255,255,.55) 0 18%, transparent 19% 58%, rgba(255,255,255,.7) 60% 72%, transparent 74%)'; st.opacity = 0.1 + rnd() * 0.2; }
      else if (th.deco === 'sparks') { const z = 10 + rnd() * 22; st.width = st.height = z + 'px'; st.background = rnd() < 0.5 ? '#fde047' : '#7dd3fc'; st.clipPath = 'polygon(50% 0,58% 38%,100% 50%,58% 62%,50% 100%,42% 62%,0 50%,42% 38%)'; st.opacity = 0.14 + rnd() * 0.24; }
      else if (th.deco === 'atoms') { const z = 26 + rnd() * 46; st.width = st.height = z + 'px'; st.background = 'radial-gradient(circle, rgba(255,255,255,.8) 0 12%, transparent 13%)'; st.border = '2px solid rgba(255,255,255,.55)'; st.borderRadius = '50%'; st.transform = 'scaleY(.4)'; st.opacity = 0.1 + rnd() * 0.2; }
      else if (th.deco === 'pollen') { st.borderRadius = '50%'; st.background = rnd() < 0.5 ? '#ffe066' : '#ffffff'; st.width = st.height = (5 + rnd() * 14) + 'px'; }
      const d = h('div', 'deco', '', st); bg.appendChild(d);
      BG.decos.push({ d, ax: 20 + rnd() * 50, ay: 25 + rnd() * 60, sp: 0.12 + rnd() * 0.5, ph: rnd() * 6.28, rot: (rnd() - 0.5) * 30, up: th.deco === 'embers' || th.deco === 'bubbles' || th.deco === 'pollen' });
    }
  }
  function updateBg(t) {
    for (const o of BG.decos) {
      const a = t * o.sp + o.ph;
      const y = o.up ? -((t * 18 * (o.sp + 0.3) + o.ph * 80) % (H + 80)) + 40 : Math.cos(a * 0.8) * o.ay;
      o.d.style.transform = 'translate3d(' + (Math.sin(a) * o.ax).toFixed(1) + 'px,' + y.toFixed(1) + 'px,0) rotate(' + (t * o.rot).toFixed(1) + 'deg)';
    }
  }

  // ───────────── engine ─────────────
  const SCENES = {};
  const ENGINE = { ready: false, info: null, vo: false, SCENES, THEMES, h, E, W, H, FPS, TR, WPS, rnd, clamp, Scene, Item, Txt, sprite, rich, dispText, sayText, nWords, voDur: (s) => voDur(sayText(s)) };
  window.ENGINE = ENGINE;
  let scenes = [], starts = [], total = 0, LESSON = null, swipe, hudBar, assetNames = new Set();

  function expand(list) {
    const out = [];
    for (const s of list) {
      if (s.t === 'table' && s.per && s.rows.length > s.per) {
        const pages = Math.ceil(s.rows.length / s.per);
        for (let p = 0; p < pages; p++) out.push(Object.assign({}, s, { rows: s.rows.slice(p * s.per, (p + 1) * s.per), voRows: s.voRows ? s.voRows.slice(p * s.per, (p + 1) * s.per) : null, page: p + 1, pages, per: 0, note: p === pages - 1 ? s.note : null, intro: p === 0 ? s.intro : null, actor: p === 0 ? s.actor : s.actor2, pre: p === 0 ? s.pre : false }));
      } else if (s.t === 'qa' && s.items.length > (s.per || 3)) {
        const per = s.per || 3, pages = Math.ceil(s.items.length / per);
        for (let p = 0; p < pages; p++) out.push(Object.assign({}, s, { items: s.items.slice(p * per, (p + 1) * per), page: p + 1, pages, per, pre: p === 0 ? s.pre : false }));
      } else out.push(s);
    }
    return out;
  }
  function collect(o, set) {
    if (typeof o === 'string') { if (ASSET.man[o]) set.add(o); } else if (Array.isArray(o)) o.forEach((x) => collect(x, set)); else if (o && typeof o === 'object') Object.values(o).forEach((x) => collect(x, set));
  }

  ENGINE.aspect = (n) => { const m = ASSET.man[n]; return m && m.w ? m.w / m.h : 1; };
  // stage position of a named anchor of an asset drawn into box {x,y,w,h} (object-fit: contain)
  ENGINE.anchor = (img, key, b) => {
    const a = (ASSET.anc[img] || {})[key]; if (!a) { console.warn('no anchor', img, key); return [b.x + b.w / 2, b.y + b.h / 2]; }
    const ar = ENGINE.aspect(img); let dw = b.w, dh = b.h; if (b.w / b.h > ar) dw = b.h * ar; else dh = b.w / ar;
    return [b.x + (b.w - dw) / 2 + a[0] * dw, b.y + (b.h - dh) / 2 + a[1] * dh];
  };
  ENGINE.boot = async function (L) {
    LESSON = L;
    CHEM = /^chem/.test(L.id || '');
    ENGINE.vo = !!L.vo; if (L.voWps) VO_WPS = L.voWps;
    // recorded narration: per-scene speed factors so every scene lasts exactly as long as its voice paragraph
    if (L.vo) { try { const r = await fetch('../content/' + L.id + '.voice.json', { cache: 'no-store' }); if (r.ok) L.voice = await r.json(); } catch (e) {} }
    const VO_BASE = VO_WPS;
    await loadManifest();
    await document.fonts.ready;
    const loads = [];
    for (const w of [400, 600, 700, 800, 900]) loads.push(document.fonts.load(w + ' 30px Cairo', 'أبجد 123 abc').catch(() => {}));
    for (const f of ['Lalezar', 'AmiriQuran']) loads.push(document.fonts.load('400 30px ' + f, 'أبجد 123').catch(() => {}));
    for (const f of ['Amiri', 'ReemKufi', 'ArefRuqaa', 'Changa']) for (const w of [400, 700]) loads.push(document.fonts.load(w + ' 30px ' + f, 'أبجد 123').catch(() => {}));
    await Promise.all(loads);
    const th = THEMES[L.theme] || THEMES.space;
    buildBg(th);
    const host = document.getElementById('scenes');
    const specs = expand(L.scenes);
    collect(specs, assetNames);
    await Promise.all([...assetNames].map(loadStill));
    let t0 = 0;
    for (let i = 0; i < specs.length; i++) {
      const sp = specs[i];
      VO_WPS = VO_BASE * (L.voice && L.voice.scale && L.voice.scale[i] ? L.voice.scale[i] : 1);
      const S = new Scene(sp, L);
      host.appendChild(S.root);
      const b = SCENES[sp.t];
      if (!b) throw new Error('unknown scene type ' + sp.t);
      b(sp, S);
      if (sp.mascot) ENGINE.mascot(S, sp.mascot);
      if (sp.actors) sp.actors.forEach((a) => ENGINE.actor(S, a));
      if (ENGINE.vo) {
        // read the heading first, then shift the scene body so its narration starts after it
        const pre = sp.pre === false ? null : (typeof sp.pre === 'string' ? sp.pre : [sp.kicker, sp.title].filter((x) => typeof x === 'string' && x).join('. '));
        if (pre && !['cover', 'story', 'toc'].includes(sp.t)) {
          const d = S.voAdd(0.25, pre, true);
          if (d) { S.shift = Math.max(0, 0.25 + d + 0.2 - 0.55); S.dur += S.shift; }
        }
      }
      S.root.style.display = 'none';
      S.start = t0; S.idx = i;
      scenes.push(S);
      starts.push(t0);
      t0 += S.dur - (i < specs.length - 1 ? TR : 0);
    }
    VO_WPS = VO_BASE;
    total = scenes.length ? scenes[scenes.length - 1].start + scenes[scenes.length - 1].dur : 0;
    // lesson-level overlays
    swipe = h('div', 'swipe'); swipe.style.display = 'none'; document.getElementById('fx').appendChild(swipe);
    hudBar = document.querySelector('#hud .bar');
    document.querySelector('#hud .lbl').textContent = L.label || '';
    const cues = [];
    scenes.forEach((S, i) => {
      if (i > 0) cues.push({ t: S.start, n: 'whoosh', g: 0.9, r: 1 });
      S.cues.forEach((c) => cues.push({ t: +(S.start + c.t + (c.ns ? 0 : S.shift)).toFixed(3), n: c.n, g: c.g, r: +c.r.toFixed(3) }));
    });
    cues.sort((a, b) => a.t - b.t);
    const vo = scenes.map((S) => S.vo.map((v) => ({ t: +(S.start + v.at + (v.ns ? 0 : S.shift)).toFixed(2), d: +v.dur.toFixed(2), s: v.say })).sort((a, b) => a.t - b.t));
    ENGINE.info = { total, fps: FPS, cues, theme: L.theme, music: L.music || null, voWps: VO_WPS, vo: ENGINE.vo ? vo : null, scenes: scenes.map((s) => ({ start: s.start, dur: s.dur, type: s.spec.t, title: s.spec.title || s.spec.kicker || s.spec.term || null })) };
    ENGINE.ready = true;
  };

  const loaded = new Set();
  ENGINE.seek = async function (t) {
    // load loop-sprites for scenes that are active now or within the next 2.5 s; free ones that are far in the past
    const need = new Set();
    scenes.forEach((S) => { if (t >= S.start - 2.5 && t < S.start + S.dur) S.loops.forEach((n) => need.add(n)); });
    for (const n of [...loaded]) if (!need.has(n)) { unloadLoop(n); loaded.delete(n); }
    await Promise.all([...need].filter((n) => !loaded.has(n)).map(async (n) => { await loadLoop(n); loaded.add(n); }));
    updateBg(t);
    let any = false;
    scenes.forEach((S) => {
      const lt = t - S.start;
      const on = lt >= -0.001 && lt < S.dur;
      const st = S.root.style;
      if (!on) { if (S.shown) { st.display = 'none'; S.shown = false; } return; }
      if (!S.shown) { st.display = 'block'; S.shown = true; }
      S.update(Math.max(0, lt));
      const q = clamp((lt - (S.dur - TR)) / TR);
      const last = S.idx === scenes.length - 1;
      if (q > 0 && !last) { st.opacity = 1 - E.inout(q); st.transform = 'translate3d(' + (-70 * E.inout(q)).toFixed(1) + 'px,0,0) scale(' + (1 - 0.03 * q).toFixed(3) + ')'; }
      else { st.opacity = clamp(lt / 0.25 + 0.0); if (S.idx === 0) st.opacity = 1; st.transform = 'none'; }
      any = true;
    });
    // transition swipe
    let sw = false;
    for (let i = 1; i < scenes.length; i++) {
      const p = (t - starts[i]) / (TR * 0.95);
      if (p > 0 && p < 1) { swipe.style.display = 'block'; swipe.style.transform = 'translate3d(' + ((1 - E.inout(p)) * 1700 - 420).toFixed(0) + 'px,0,0) skewX(-14deg)'; swipe.style.opacity = 0.85 * (1 - Math.abs(p - 0.5) * 1.2); sw = true; break; }
    }
    if (!sw) swipe.style.display = 'none';
    hudBar.style.width = (t / total * 100).toFixed(2) + '%';
    return any;
  };
})();
