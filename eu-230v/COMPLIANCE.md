# rele-esp12f · 230 VAC variant · CE marking checklist

> [!IMPORTANT]
> **Not certified, and not legal advice.** This page lists what CE marking of the 230 VAC variant would involve and where the current design falls short. It was written from public sources on 2026-12-21. Most harmonised standards are paywalled: where this page names a standard without having read its text, it says so. A test laboratory (and, for the cybersecurity part, possibly a notified body) has the final word on which standards apply and whether the product meets them.

Every claim below carries its source in brackets, numbered as in [Sources](#sources). **Not verified** marks what could not be checked against a primary or public source.

## Contents
- [Who CE-marks the product](#who-ce-marks-the-product)
- [Applicable EU legislation](#applicable-eu-legislation)
- [Conformity assessment route](#conformity-assessment-route)
- [Candidate harmonised standards](#candidate-harmonised-standards)
- [Tests a laboratory would run](#tests-a-laboratory-would-run)
- [Technical documentation](#technical-documentation)
- [Declaration of conformity and markings](#declaration-of-conformity-and-markings)
- [Where the current design conflicts](#where-the-current-design-conflicts)
- [Suggested order of work](#suggested-order-of-work)
- [Sources](#sources)

## Who CE-marks the product

CE marking is the duty of whoever places the finished product on the EU market under their name: that party carries out the conformity assessment, draws up the technical documentation and the EU declaration of conformity, and affixes the CE marking [1, Art. 10(1)–(3)]. If assembled boards in their enclosure are sold, that is the seller. Publishing the design files under CERN-OHL-W does not by itself place a product on the market (**not verified** against the Blue Guide text; ask before selling kits or assembled boards).

## Applicable EU legislation

| Act | Why it applies | What it brings | Status of the check |
|---|---|---|---|
| **Radio Equipment Directive 2014/53/EU (RED)** | The ESP-12F transmits Wi-Fi and ESP-NOW at 2.4 GHz | Safety with the objectives of the Low Voltage Directive but **no voltage limit** (Art. 3(1)(a)), EMC (Art. 3(1)(b)), efficient use of spectrum (Art. 3(2)), and the cybersecurity requirements of Art. 3(3)(d)–(f) [1, Art. 3] | Checked [1] |
| LVD 2014/35/EU and EMC 2014/30/EU | — | **Not cited separately**: for a product with a fixed radio function, the RED covers all safety and EMC aspects, and the declaration refers to the RED [8, p. 3] | Checked [8] |
| **Delegated Regulation (EU) 2022/30** | The board reaches public NTP servers through the home router, so it is radio equipment that "can communicate itself over the internet, whether it communicates directly or via any other equipment" [10, p. 1] | Art. 3(3)(d), (e) and (f) of the RED apply from **1 August 2025** [6, p. 1] | Checked [6][10]. Whether 3(3)(e) (personal data) applies: **not verified**; see the standards table |
| **RoHS 2011/65/EU** with Delegated Directive (EU) 2015/863 | Electrical and electronic equipment | 10 restricted substances, including four phthalates added by 2015/863; CE marking, declaration and a technical file with supplier evidence [11] | Checked [11]; concentration limits not read |
| **WEEE 2012/19/EU** | Electrical equipment sold to consumers | Not part of CE, but the crossed-out wheeled bin, a producer mark and the bar under the bin (or the date) on the product, plus registration in the national register of each country [12] | Checked [12] |
| **General Product Safety Regulation (EU) 2023/988** | Applies since 13 December 2024 | For a product under the RED, only to the aspects that the RED does not cover [13] | Checked [13]; which aspects remain: **not verified** |
| **Cyber Resilience Act (EU) 2024/2847** | Product with digital elements | Reporting obligations from 11 September 2026; full application from **11 December 2027** [14] | Dates checked [14]; obligations for this product **not verified** |
| REACH Art. 33 (SVHC), networked-standby ecodesign | — | — | **Not checked** |

## Conformity assessment route

The RED offers three procedures: internal production control (Module A, Annex II), EU-type examination by a notified body followed by conformity to type (Annex III), or full quality assurance (Annex IV) [3, Art. 17].

- **Safety and EMC (Art. 3(1))**: any of the three, Module A included [3, Art. 17(2)].
- **Spectrum and cybersecurity (Art. 3(2) and 3(3))**: Module A **only if harmonised standards published in the Official Journal are applied in full** [3, Art. 17(3)]. If they are applied only in part, or do not exist, a notified body is required (Annex III or IV) [3, Art. 17(4)].
- **EN 18031-1 has a restriction**: it gives no presumption of conformity with Art. 3(3)(d) "if, when applying its clauses 6.2.5.1 and 6.2.5.2, the user is allowed not to set and use any password" [5][6, p. 2]. Self-assessment under Module A is only allowed where the standard applies and no restriction affects it [6, p. 4].

So the cheapest route, Module A without a notified body, needs EN 300 328 and EN 18031-1 to be applied **in full** and the firmware to **never** let the user skip a password. The firmware findings in [Where the current design conflicts](#where-the-current-design-conflicts) decide whether that holds today.

## Candidate harmonised standards

"Listed" means that a source shows the reference in the Official Journal under the RED. The list of harmonised standards under the RED is Implementing Decision (EU) 2022/2191, amended several times up to 2026 [4]; the versions below must be checked against its latest consolidated text before a laboratory is booked.

| RED requirement | Standard (candidate) | What it covers | Listing status |
|---|---|---|---|
| 3(1)(a) safety | **EN IEC 60669-2-1:2022** (+A11:2022) with EN 60669-1 | Electronic switches for household and similar **fixed installations**, AC only, ≤ 250 V switching voltage, ≤ 16 A [16]; the 2026 draft scope explicitly covers devices "which include integrated radio receivers and transmitters" [17] | Current EN edition from [17]. Listing under the RED: **not verified**. Closest match for a relay that sits in fixed wiring and switches a load |
| 3(1)(a) safety | EN IEC 62368-1:2020+A11:2020 | Audio/video and ICT equipment; replaced EN 60950-1, which stopped being a basis for CE marking on 20 December 2020 [15] | Version as cited in a recent Wi-Fi product declaration [9]. Listing under the RED: **not verified**. Possible alternative or complement for the supply and low-voltage part; the laboratory chooses |
| 3(1)(a) RF exposure | EN 62311 or EN 50663 | Human exposure to the radio emission | EN 50663:2017 cited in [9]. Which edition is listed: **not verified** |
| 3(1)(b) EMC | **ETSI EN 301 489-1** and **EN 301 489-17 V3.3.1** | EMC of radio equipment; Part 17 for 2.4 GHz wideband data | Part 17 V3.3.1 listed in OJ L 2025/893 with notices to read [7]. Part 1: V2.2.3 is the version cited in [9]; listing **not verified** |
| 3(1)(b) EMC | EN 55014-1/-2, or EN 55032 with EN 55035; EN IEC 61000-3-2 and EN 61000-3-3 | Emissions and immunity of the non-radio part (relay switching is a "click" source) | EN 55035:2017 listed [7]. Others **not verified**; EN 60669-2-1 may carry its own EMC clauses (**not verified**) |
| 3(2) spectrum | **ETSI EN 300 328 V2.2.2** | 2.4 GHz wideband transmitters: power, spectral density, adaptivity, receiver blocking | Listed, OJ L 34 2020/167 [7] |
| 3(3)(d) network | **EN 18031-1:2024** | Internet-connected radio equipment: access control, authentication, secure update, secure storage, secure communication and other mechanisms (ACM, AUM, SUM, SSM, SCM, …) [18] | Listed, OJ L 2025/138, **with the password restriction** above [5][7] |
| 3(3)(e) personal data | EN 18031-2:2024 | Equipment that processes personal, traffic or location data | Whether the board's data (Wi-Fi credentials, schedules, IP addresses) triggers 3(3)(e): **not verified** |
| 3(3)(f) fraud | EN 18031-3:2024 | Equipment that transfers money or virtual money [5] | Does not apply: the board handles no payments |
| RoHS | EN IEC 63000 | Technical documentation for RoHS [11] | IEC 63000 named in [11]; EN edition and listing **not verified** |

## Tests a laboratory would run

On assembled 230 V boards in the final enclosure, with the firmware version that will ship:

1. **Electrical safety** (EN 60669-2-1/-1 or EN 62368-1, as the laboratory decides): electric strength of the mains ↔ low-voltage barrier at the reinforced test voltage; clearance and creepage measured on the real board; temperature rise at 10 A; abnormal operation and single-fault tests (shorted HLK-PM01 output, failed varistor, stalled relay, F1 opening); heat and fire resistance of the enclosure and of the parts that hold mains connections; marking durability.
2. **RF exposure** assessment from the measured transmit power.
3. **EMC**: conducted and radiated emissions, discontinuous disturbance (relay clicks), ESD, radiated and conducted immunity, fast transients, surges at 230 V, voltage dips; harmonics and flicker if the laboratory requires them.
4. **Radio (EN 300 328)**: output power, power spectral density, occupied bandwidth, spurious emissions, receiver blocking and adaptivity, on the final product with its PCB antenna over the cut-out and inside the enclosure.
5. **Cybersecurity (EN 18031-1)**: documentation-based assessment of each applicable mechanism against the firmware and its threat model, plus functional checks.
6. **RoHS**: supplier declarations for every BOM line (JLCPCB/LCSC parts, HLK-PM01, relay, enclosure filament); laboratory analysis only where evidence is missing.

## Technical documentation

Annex V of the RED lists the content [2]. Mapping to the repository:

| Annex V item [2] | In the repository today | Missing |
|---|---|---|
| (a) General description, external features, marking, firmware version, user and installation information | `eu-230v/README.md`, root README, `firmware/README.md`, `enclosure/README.md` | A 230 V user and installation manual in the language of the country of sale [1, Art. 10(8)], with the upstream ≤ 10 A breaker requirement, frequency band and maximum RF power; a marking drawing |
| (b) Design and manufacturing drawings | `eu-230v/schematic.pdf`, KiCad project, Gerbers, BOM, CPL, enclosure STEP | 230 VAC base engraved `220-240 VAC / MAX 10 A` (`enclosure/stl/enclosure_base_230v.stl`) |
| (c) Explanations to understand them | READMEs, `verification/` | — |
| (d) Harmonised standards applied, and other solutions | — | Final list, with versions, after the laboratory review |
| (e) EU declaration of conformity | — | To write after the tests |
| (f) EU-type examination certificate | — | Only if a notified body is involved |
| (g) Design calculations and examinations | Measured distances and component checks in `eu-230v/README.md`; kicad-verify results | Risk assessment against the chosen safety standard; cybersecurity risk assessment and threat model |
| (h) Test reports | — | All laboratory reports |
| (i) Art. 10(2) statement and packaging information | — | Statement that the board can operate in at least one member state without breaching spectrum rules |

The technical documentation and the declaration are kept for 10 years [1, Art. 10(4)].

## Declaration of conformity and markings

**EU declaration of conformity** (Annex VI [2]): product and type identification; manufacturer's name and address; statement of sole responsibility; object of the declaration (a picture may be included); conformity with 2014/53/EU and the other applicable acts (RoHS); harmonised standards with versions; notified body, if any; accessories and software (firmware version); place, date, name, function and signature. A **simplified declaration** (Annex VII [2]) may accompany each unit instead, with an internet address for the full text [1, Art. 10(9)].

**On the product** (or, where not possible, its packaging and documents):
- CE marking, visible, legible and indelible, before placing on the market; also on the packaging. A notified body number follows it only under Annex IV [3, Art. 20]. It may be smaller than 5 mm if it stays legible [3, Art. 19].
- Type, batch or serial number [1, Art. 10(6)].
- Manufacturer's name, registered trade name or mark, and postal address [1, Art. 10(7)].
- Crossed-out wheeled bin with the bar or date, and the producer mark [12].
- Ratings (230 V~ 50 Hz, 10 A) and any symbols the safety standard requires (**not verified**, depends on the standard).

**With the product**: instructions and safety information in a language easily understood in the country of sale, including the **frequency band(s)** and the **maximum RF power** [1, Art. 10(8)], and the copy of the declaration or the simplified one [1, Art. 10(9)].

## Where the current design conflicts

Ordered by how much each one blocks CE marking.

### 1. HLK-PM01 supply: no certificate, conflicting isolation figure, old standard

- The Hi-Link datasheet copy used for the design states **2500 VAC** input–output insulation, says the module is "designed to meet" UL and CE safety requirements, cites **EN 60950** with no certificate number, and designs the input around a **0.5 A** fuse [19]. The LCSC and JLCPCB listings of the same part show **3 kV / 3000 VAC** [20][21]. Two different figures from two sources: the current Hi-Link datasheet and a real certificate are needed before relying on either.
- EN 60950-1 has not been a basis for CE marking since 20 December 2020 [15], so even a valid EN 60950 certificate would have to be re-assessed under the current standard.
- The module forms part of the reinforced mains ↔ low-voltage barrier. Without a certificate under a current standard, the laboratory would have to test it as part of the product; with the 2500 VAC figure it is likely to fail a reinforced electric strength test. The common figure of 3000 VAC for reinforced insulation at 230 V is **not verified** here against the standard's table (the public ECMA-287 text gives test voltages by withstand voltage, with reinforced at 160 % of basic [22, Table 3.15]).
- The board uses **F1 T1A**; the cited datasheet designs for 0.5 A [19]. Another Hi-Link-family datasheet (PMxx series from another maker, not this part) recommends 1–2 A slow-blow [23], so the value depends on the exact datasheet; the safety test of a shorted output decides.

**Proposal (needs Migue's decision):** replace PS1 with a 5 V module of the same power class that has a published EN/IEC 62368-1 (or IEC 61558) certificate and ≥ 3000 VAC input–output, and set F1 to its datasheet value. This changes the footprint and the layout of the top-left corner, so it is a hardware task of its own.

**Status (2026-12-21):** a separate version of this board with a Mean Well IRM-03-5 (TÜV EN 62368-1, 4.2 kVAC) is in [`eu-230v-irm03/`](../eu-230v-irm03/); this folder keeps the HLK-PM01. Its open points (pin 5, fuse condition, certificate lookup) are in [`eu-230v-irm03/README.md`](../eu-230v-irm03/README.md#open-points-before-an-order).

### 2. Firmware: password and update paths (EN 18031-1)

Findings from reading `firmware/` on `main` (1.6.4), **not tested on a board**:
- **Shared, public setup access point password.** Every unit opens `SmartRele-XXXXXX` with the same WPA2 password `smartrele` (`firmware/src/network.h`), documented as public in `firmware/README.md`. A password common to all units is the kind of default that EN 18031-1's authentication mechanisms target; how clauses 6.2.5.x judge it: **not verified** (the standard text was not read).
- **ESP-NOW works without an admin password.** `firmware/README.md` states that without an admin password any LoadPilot master in range can control the relay. The ESP-NOW key is derived from the admin password (`lib/lplink/RelayProto.cpp`, `deriveKey`); with an empty password it is derived from a public string.
- **ESP-NOW firmware updates without an admin password.** `RelayEndpoint.cpp` starts an update on `OtaBegin` after the message passes the HMAC check, and nothing in the path seen checks that an admin password is set. Updates are checked for size, SHA-256, image header and the board mark, but they carry no signature. If confirmed on a board, a unit still in setup mode would accept new firmware from anyone in radio range who knows the protocol, which goes against the 1.6.3 rule "no OTA without a password" and against the EN 18031-1 restriction on users who are allowed not to set a password [5][6].
- **Plain HTTP** for the web interface and API, and **passwords stored unencrypted** in flash (`firmware/README.md`). EN 18031-1 has secure communication (SCM) and secure storage (SSM) mechanisms [18]; whether a local-only HTTP interface with Digest authentication is acceptable depends on the risk assessment.
- Firmware 1.6.3 and 1.6.4 have not run on a board yet.

**Proposal (needs Migue's decision):** a firmware task that (a) refuses ESP-NOW commands and updates while no admin password is set, (b) gives each unit a unique setup password printed on a label (the 1.6.3 changelog already names this as left for a later board revision), and (c) writes the EN 18031-1 risk assessment. Not done here: this page changes no code.

### 3. Enclosure

- `enclosure/README.md` recommends PETG or ASA/ABS and notes that these common filaments are not self-extinguishing (not UL94 V-0), with flame-retardant materials as the correct practice for a permanent mains installation. Safety standards set glow-wire or flammability requirements for insulating parts that hold current-carrying connections; as an example of the kind of requirement, IEC 60335-1 (household appliances, not this product's standard) requires 850 °C glow-wire for such parts in unattended appliances above 0.2 A [24]. The figure for EN 60669-1/-2-1: **not verified**. A printed PETG or ASA enclosure is unlikely to pass without a certified flame-retardant material.
- The 230 VAC base (`enclosure/stl/enclosure_base_230v.stl`) engraves `220-240 VAC / MAX 10 A`; the markings listed above are still missing.
- The enclosure's 1.5 mm vents (IP3X claim, not tested) and the strain relief would be checked against the chosen safety standard.

### 4. Radio module evidence

- The only RF test report found for the Ai-Thinker module family is an **R&TTE** report for the **ESP-12** (not 12F) from December 2014, against EN 300 328 **V1.8.1** [25]. It predates the RED and the current V2.2.2 [7]. No RED certificate for the ESP-12F was found (**not verified**; ask the supplier).
- A pre-certified module does not remove the host's duty: the host manufacturer must assess that the integrated radio still complies, though it need not repeat all of the module maker's work [8, pp. 2–3]. Radiated tests on the final product (antenna over the cut-out, inside the enclosure) are needed either way.

### 5. Untested hardware and insulation assumptions

- The 230 V variant has not been built. Its clearance and creepage rules (5 mm reinforced, 2.5 mm line–neutral) come from public copies of IEC 60664-1 and IEC 60950-1 tables, **not** from the text of EN 60669-1 or EN 62368-1 (see `eu-230v/README.md`). The laboratory measures them on the real board.
- The relay's open contact (L_IN ↔ L_OUT) has 2.12 mm clearance and ≥ 3 mm creepage. What the chosen standard asks of the contact gap and of the "off" marking (for example whether the load must be declared as not isolated when off): **not verified**.
- Open points already listed in `eu-230v/README.md` (resistor overload rating, CTR at low current) feed the single-fault tests.

### 6. Terminal block

J1 (Kangnex WJ500V-5.08-3P) is rated 250 V / 18 A on its LCSC page. Its compliance with the terminal-block standard that the safety standard references, and the wire range for fixed wiring, were **not checked**.

## Suggested order of work

1. Decide the HLK-PM01 replacement (conflict 1) and the firmware security changes (conflict 2); both change what the laboratory tests.
2. Choose the enclosure material and regenerate the enclosure with 230 V markings (conflict 3).
3. Build and bench-test 230 V boards (bring-up, thermal, switching), as for the 120 V board.
4. Ask one or two EU laboratories for a quote with this page as the scope; ask which safety standard they would apply (EN 60669-2-1 or EN 62368-1) and whether EN 18031-2 applies.
5. Write the user manual, the cybersecurity risk assessment and the marking drawing; collect RoHS evidence from suppliers.
6. Run the tests, fix, repeat; then write the declaration and affix the CE marking.

## Sources

Retrieved 2026-12-21 unless stated otherwise.

1. Directive 2014/53/EU, Article 10, [legislation.gov.uk copy](https://www.legislation.gov.uk/eudr/2014/53/article/10).
2. Directive 2014/53/EU, Annexes (II, V, VI, VII), [legislation.gov.uk copy](https://www.legislation.gov.uk/eudr/2014/53/annexes/data.htm).
3. Directive 2014/53/EU, Chapter III (Articles 17, 19, 20), [legislation.gov.uk copy](https://www.legislation.gov.uk/eudr/2014/53/chapter/III). Article 3 from [Chapter I](https://www.legislation.gov.uk/eudr/2014/53/chapter/I).
4. European Commission, [harmonised standards for radio equipment](https://single-market-economy.ec.europa.eu/single-market/goods/european-standards/harmonised-standards/radio-equipment_en): Implementing Decision (EU) 2022/2191 and its amendments.
5. Ezurio, [Understanding Commission Implementing Decision (EU) 2025/138](https://www.ezurio.com/resources/blog/understanding-eu-commission-implementation-of-decision-eu-2025-138-new-harmonized-standards-and-restrictions) (restrictions on EN 18031-1, -2, -3). Official text: [EUR-Lex, Decision (EU) 2025/138](https://eur-lex.europa.eu/eli/dec_impl/2025/138/oj/eng) (not readable from here).
6. Spanish Ministry for Digital Transformation, [Guía de aplicación de la EN 18031](https://digital.gob.es/content/dam/portal-mtdfp/avance-digital/telecomunicacion-e-infraestructuras-digitales/areas_interes/equipos-telecomunicacion/documents/Guia-aplicacion-EN-18031.pdf).
7. IBF Solutions, [RED summary list of harmonised standards](https://www.ibf-solutions.com/fileadmin/Dateidownloads/Amtsblaetter/radio-equipment-directive-2014-53-eu-summary-list-of-harmonised-standards.pdf) (copy of the Commission list; EN 300 328 V2.2.2, EN 301 489-17 V3.3.1, EN 18031-1:2024, EN 55035:2017).
8. CAPIEL / GAMBICA, [Applicability of the Radio Equipment Directive](https://www.gambica.org.uk/static/71f2e8a6-6723-462f-b49369af0ba22137/Applicability-of-the-Radio-Equipment-Directive-August-2020.pdf), August 2020.
9. Philips (TPV), [EU declaration of conformity of a Wi-Fi product](https://www.documents.philips.com/assets/20230512/958470a6c177418badd2b00000fe0cba.pdf), 2023: an example of the standard versions a laboratory cites.
10. Orgalim, [Common understanding of the term internet-connected radio equipment](https://orgalim.eu/wp-content/uploads/Common-understanding-of-the-term-Internet-connected-radio-equipment_130922-1.pdf), 2022.
11. Intertek, [EU RoHS directive](https://www.intertek.com/rohs/eu-directive).
12. European Commission, Your Europe, [WEEE label](https://europa.eu/youreurope/business/product-requirements/labels-markings/weee-label//index_en.htm).
13. EU-OSHA, [Regulation (EU) 2023/988 on general product safety](https://osha.europa.eu/sk/legislation/directive/regulation-2023988eu-general-product-safety).
14. European Commission, [Cyber Resilience Act implementation](https://digital-strategy.ec.europa.eu/en/factpages/cyber-resilience-act-implementation).
15. RECOM, [The safety standard landscape after IEC 60950](https://recom-power.com/en/rec-n--the-safety-standard-landscape-after-60950-83.html).
16. European Commission JRC, [IEC 60669-2-1 scope](https://ses.jrc.ec.europa.eu/eirie/en/standard-regulations/switches-household-and-similar-fixed-electrical-installations-part-2-1).
17. iTeh Standards, [prEN IEC 60669-2-1:2026](https://standards.iteh.ai/catalog/standards/clc/f172c65d-af69-4f11-bec8-b2c392b2608d/pren-iec-60669-2-1-2026) (draft scope and current EN edition).
18. NEK, [EN 18031-1:2024 preview](https://www.nek.no/wp-content/uploads/2025/02/nek-en-18031-1_2024_en_001.pdf) (scope and mechanism list; clause 6.2.5 not in the preview).
19. Hi-Link, [HLK-PM01 datasheet copy](https://cdn.hackaday.io/files/1813827760247488/Datasheet-HLK-PM01.pdf) (undated).
20. LCSC, [HLK-PM01, C209903](https://www.lcsc.com/product-detail/C209903.html).
21. JLCPCB, [HLK-PM01, C209903](https://jlcpcb.com/partdetail/HILINK-HLKPM01/C209903).
22. Ecma International, [ECMA-287, 2nd edition](https://www.ecma-international.org/wp-content/uploads/ECMA-287_2nd_edition_december_2002.pdf), Table 3.15.
23. Shenzhen Yichuan Electronics, [PMxx series datasheet](https://atta.szlcsc.com/upload/public/pdf/source/20250325/9CF7F76B62B04C4CFCC7A42951588D99.pdf) (another maker's PM01-type module; used only to show that fuse advice varies).
24. TE Connectivity, [Glow wire testing for the appliance industry](https://te.com/content/dam/te-com/documents/appliances/global/glow-wire-testing-for-appliance-industry.pdf).
25. BCTC, [R&TTE test report for the Ai-Thinker ESP-12](https://www.itu.int/en/ITU-D/Technology/Documents/Events2016/CI_Training_ARB_Tunis_April16/Session8/BCTC-141212471.pdf), December 2014.
