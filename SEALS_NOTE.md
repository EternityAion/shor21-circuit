# Seals note (Dec 16, 2026)

Several record folders carry sealed hash lists (MANIFEST.sha256, SHA256SUMS, PLAN_SEAL files and single-file .sha256 files). Every seal ships exactly as it was written, unchanged. This note explains every sealed entry whose file is not in this package, and every sealed entry whose file ships only as a public copy.

To check a seal, run `sha256sum -c` (or `shasum -a 256 -c`) inside its folder. Expect three kinds of lines: files that ship unchanged check OK; files listed below as not shipped are missing; files that ship as public copies fail, because their hash changed when internal names and account details were removed (INDEX.md, section "Public copies", gives each original and public hash).

Some seals list paths with a size prefix or a leading `./`; one (PLAN_SEAL_v2) lists an absolute path from the lab computer. These are shown as written in the seal.

## Sealed files deliberately not shipped

### `records/hardware_2026-12-11/x4_echo_run/SHA256SUMS.txt`

18 entries: 14 ship unchanged, 3 ship as public copies, 1 not shipped.

- `../../../milestones/results_table_2026-12-11_v21_PROPOSAL.md` sha256 `e00848f9e7e01c65fe1195c8be03efb5a52c1cbddf61753fc06bd19ff5a1a4eb`: lab-internal results-table proposal; left out (the run record itself is shipped)

### `records/hardware_2026-12-11/x4_echo_run_kingston/SHA256SUMS.txt`

17 entries: 14 ship unchanged, 3 ship as public copies, 0 not shipped.


### `records/hardware_2026-12-11/x4_echo_run_marrakesh/SHA256SUMS.txt`

19 entries: 16 ship unchanged, 3 ship as public copies, 0 not shipped.


### `records/machines_2026-12-02/MANIFEST.sha256`

67 entries: 35 ship unchanged, 12 ship as public copies, 20 not shipped.

- `SECTION_machines.pdf` sha256 `c82a4688f94ed3117873bcc4d165a62f189a98dc9566a8d8cdec1ddf3fe7b706`: PDF rendering of a Markdown report; the Markdown source is shipped
- `code/build_pdf.py` sha256 `9a84c02662e1f3eb452c2b06c3ddcb2526f0c63b6922d017193d30a01d625b70`: PDF build tool; not needed to check any result
- `data/m_results_iqm_star24.json` sha256 `786981810512d8f3e15eedfc346dfbf4adaa64716f448262e9602517b474f22d`: replaced on disk after sealing; see the IQM Star 24 section below
- `logs/run_star24.log` sha256 `94e23e9c4d9eace886a8706926c8c8fbeb2e5cc8b0f0c13ae1ba7f35f73e522e`: replaced on disk after sealing; see the IQM Star 24 section below
- `render_check/page-1.png` sha256 `74b5d0e7e3fc44b37ec2d4ba4abed9a03ba538dbaa209cfc057053a7b07260af`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `render_check/page-2.png` sha256 `3a3fd6d9a209c051c042eed082f5a1882c576ef1c819e143294388d64af4ce45`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `render_check/page-3.png` sha256 `349c7c7a89cfe7f5c1c91355fbd017da19b90389eb0cd09238f8e2b8109a9d94`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `render_check/page-4.png` sha256 `07806c237ef797cc3f1f8fa54527145674151d6ba93c9a8cf3004dc2bbeb0ca7`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `render_check/page-5.png` sha256 `4d0f6fc5dfeab3a95fb8b33a9416a0a4ca48a558558303573f78424cc78814f2`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `render_check/page-6.png` sha256 `3db6ca6fb7bde6c25d84c9b069eca5192900cf21c246d1641945197057abf4d6`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `sources/arxiv_2611.14114.html` sha256 `728bb8eadf29295bd91967c6513f6184efba4ed0fdb2ed58ae99ef7b3456fe80`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/iqmacademy_calculator_chunk_2026-12-02.js` sha256 `f39cc2ce0aa3de61ed49d7cded83433791c0c30a9dc5425d8a39d22cde398c88`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/iqmacademy_resource_calculator_2026-12-02.html` sha256 `53c865dbdf3333566275f8f737cae5edd300a81abca085f6d65b015c9420376f`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/opensuperqplus_demonstrators_2026-12-02.html` sha256 `ae64f22df31e62b8b0e4afadc14fbced1a561afb6238e3452becd405f585f8be`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/qi_backend_types_2026-12-02.json` sha256 `59fc0d4fa7b2c97657460b6404a132a123ee89fd7500dbb580a023adc642f781`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/qi_terms_text_2026-12-02.txt` sha256 `7c969b9e01109513907d4c7acb3a8e687b763c1a43e15eebb7e9dcdfdabd45d7`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/www_quantum-inspire_com_backends_.html` sha256 `53b1723afde0909013262a606e42c02307e330c99f04ea335d118e177c9c382b`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/www_quantum-inspire_com_kbase_tuna-operational-specifics_.html` sha256 `1ec1a14431b4bc42a62cbefebb66d5fa507569672ca32dba3edb708b7c30b87c`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/www_quantum-inspire_com_terms-and-conditions_.html` sha256 `5ea6c5773a61646bf862b7bdb60f67d63c8083df0540e7aa91b10ed325ee9fd5`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `sources/www_quantuminspire_com_terms-and-conditions_.html` sha256 `df2805c894f91cbafa3449a7f8d359f6688fb358db5831500b4e732b93ce0b3b`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md

### `records/plan_2026-11-30/MANIFEST.sha256`

92 entries: 69 ship unchanged, 1 ship as public copies, 22 not shipped.

- `./PROPOSED_PLAN_EDITS.md` sha256 `63c79d13b6b06821204dc62864b4656ae145a96ec60df1b4d717a61829fec6d3`: interim draft, superseded; left out as an interim snapshot
- `./README.md` sha256 `e273c3a1d37133e330366b6307d4d42238b3bacb5649539bb64a78a3e40636c5`: folder working note (build note); left out
- `./S2_HONESTY_RULE_PREREG_DRAFT.md` sha256 `7f7f810dfec161a953f812223ad58165ea9fd90dbc70cbd177bcbd295134e9b9`: interim draft, superseded; left out as an interim snapshot
- `./S3_STATS_TEST_PREREG_DRAFT.md` sha256 `e58dfa6112a3e816a126cdfa8bb9041f7ec4e37356506ebacecebf38f6e090c5`: interim draft, superseded; left out as an interim snapshot
- `./SHOR21_PLAN_REVIEW.pdf` sha256 `eca2f52973be4cc36b17f96b8feb099dd1b4da64ffbcc6d76954169cff98565d`: PDF rendering of a Markdown report; the Markdown source is shipped
- `./code/build_pdf.py` sha256 `93b7d49f5cee5d93e723bc481dcbaa3c3bb36fce7040e3de582fc1f21c9dae12`: PDF build tool; not needed to check any result
- `./render_check/SHOR21_PLAN_REVIEW.html` sha256 `6cc98c407a7316c2fcf371db7b893152d109dab0a57e0d46d712167b0323f4cf`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-1.png` sha256 `68af044828a9d3dcbbcbd50ff8538a253ddea8719f55450b2441d641cc710c10`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-2.png` sha256 `53ab2330149581272a319bbf7a4f69bb83f8100875d970edbe71f47a5ea98842`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-3.png` sha256 `873d61c6f63ccfca55c2188c6dbd31d30bcc2d2fb08d99d3f7a3e3e108f51766`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-4.png` sha256 `6cbd903231d23dc9c6838d3a4ab17c38e3f2b6dec82f44ae6623982e84d981d6`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-5.png` sha256 `7e80dffbdc947ef1d76da7a0b4bd4bc190c2f142913917f189b481185826d7f0`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-6.png` sha256 `43aff8250d222fbdc38e76dbaeab62a0a73bc025c7b21b0757864382ebe72d63`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-7.png` sha256 `03d49f39b5c49fa3c2b6329519e5814092b5f13aa58ed816346758e1627e1bcb`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-8.png` sha256 `59de521489c31915071b961bcfc9507ddd7eb73bb9f40d8066787a177e8e7a34`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./render_check/page-9.png` sha256 `db44a191bbd19a8dfd74201a3babfda684cb8cca0947caf72ed5eb9f8ceb07c1`: rendered page images used to check a PDF layout; the Markdown source is shipped
- `./sources/algassert_post_2500.html` sha256 `7d0d2aa17c6c9b852e2f4afb6c44312cb0251a418249a9766606ef5e0757e864`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `./sources/algassert_post_2601.html` sha256 `90f987555e8a3e2323d256653601095f422271efa134672ac4e6ca1c380fecd2`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `./sources/algassert_post_2601.txt` sha256 `6f6b2ab7c577fae3567826d98c172f531fc0868bd10a0596718d63300a995244`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `./sources/helios_arxiv.html` sha256 `a360590b54fe114eac0dd9eb47395eb869d8acda9d45a099762c34b604f3908b`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `./sources/helios_arxiv.txt` sha256 `2415b1976e160cd1b50bad780cc429526202ec0da2af26e2db490b55e773bcff`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md
- `./sources/helios_arxiv_abs.html` sha256 `0f73599c7fede268d489c1be122d85f14652c830e0a0801c89e795a4d6b3df91`: third-party material (copy of an outside web page, paper or file); not redistributed. The source is cited in README.md

### `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256`

25 entries: 11 ship unchanged, 14 ship as public copies, 0 not shipped.


### `records/rtof_full_2026-12-03/fix_2026-12-03/MANIFEST_fix.sha256`

4 entries: 3 ship unchanged, 1 ship as public copies, 0 not shipped.


### `records/stage_b_2026-12-04/SHA256SUMS`

67 entries: 65 ship unchanged, 0 ship as public copies, 2 not shipped.

- `STAGE_B_REPORT_2026-12-04.pdf` sha256 `37660c9426b8211ec3c0780355f386a8b6df94278ee7eff0e1e8a00043424109`: PDF rendering of a Markdown report; the Markdown source is shipped
- `code/build_report_pdf.py` sha256 `cf717d698b9f3269a814c5865fa977177da3e5b41d86fa10b8d6f4fbc6f1b856`: PDF build tool; not needed to check any result

### `records/x4_echo_plan_2026-12-11/PLAN_SEAL.sha256`

6 entries: 5 ship unchanged, 1 ship as public copies, 0 not shipped.


### `records/x4_echo_plan_2026-12-11/PLAN_SEAL_v2.sha256`

6 entries: 5 ship unchanged, 0 ship as public copies, 1 not shipped.

- `milestones/ceilings.json (absolute path on the lab computer)` sha256 `cde4e9c619e46e8ce4ee67c9b5e8cb1bd76493ebba331a0d9d19433558eff651`: lab-internal budget and ceilings ledger; left out

### `records/x4_echo_plan_v3_2026-12-11/PLAN_SEAL_v3.sha256`

19 entries: 16 ship unchanged, 3 ship as public copies, 0 not shipped.


## IQM Star 24: why two sealed hashes differ from the lab's current files

The machines study seal (`records/machines_2026-12-02/MANIFEST.sha256`) was written Wed Dec 2, 2026 at 9:05 PM ET. It lists:

- `data/m_results_iqm_star24.json`: 16,846 bytes, sha256 `786981810512d8f3e15eedfc346dfbf4adaa64716f448262e9602517b474f22d`. This file was written by `code/m_star24_finish.py` at 9:03:47 PM ET on Dec 2. It is byte-identical to the "star24" block of the sealed, shipped `data/machines_all_numbers_2026-12-02.json` written out on its own (checked by sha256 of the extracted block, before the public-copy edits).
- `logs/run_star24.log`: 3,264 bytes, sha256 `94e23e9c4d9eace886a8706926c8c8fbeb2e5cc8b0f0c13ae1ba7f35f73e522e` (seeds 1 to 8).

An earlier background run of `code/m_star24_resonator.py`, started about 7:45 PM ET on Dec 2 (wall time 32,575.7 s), was still running when the seal was written. It finished at 4:48:09 AM ET on Thu Dec 3 and wrote its own output over both files:

- `data/m_results_iqm_star24.json` became 10,368 bytes, sha256 `6ab9915d3471b34c94f5b91b9047e4b087d4d8017ad6ce8835f50e27a7985f7f` (run_at 2026-12-03 04:48:09 ET). This later file is the one shipped here and the one cited in INDEX.md item 32.
- `logs/run_star24.log` gained five summary lines (1,030 bytes) and became 4,294 bytes, sha256 `8cc82b4718091d4fc04f781081ea63c609f2fbc20e732b170656352175b65eb8`. Its first eight lines are byte-identical to the sealed log. This later file is shipped.

Evidence: the file times inside the lab's Dec 3 7:20 PM ET backup archive show both files at 4:48 AM on Dec 3, and that backup and every later one hold the later hashes. The Dec 2 7:22 PM ET backup holds no Star 24 file.

What differs between the two versions of the json: the plain-routing density-matrix success is 0.017744 in the sealed file and 0.017592 in the later one (no-idle 0.017714 and 0.016343); the error-per-shot product is 1.5950e-07 and 1.5943e-07; the later file lists all 24 calibrated qubits instead of 16, drops 13 bookkeeping keys (such as stage, transpile_wall_s and ideal_wall_s) and adds wall_s. The hold-variant numbers are the same in both. The study's text (`SECTION_machines.md`) and `machines_all_numbers_2026-12-02.json` use the sealed numbers (0.018, with 0.018 no-idle; 1.60e-07). The conclusion, that no hold variant lowers the two-qubit count or depth and that success stays just above the 0.0156 floor, is the same in both versions. The sealed version of the json is not shipped as a separate file, but its full content is the "star24" block inside `machines_all_numbers_2026-12-02.json` (shipped as a public copy, whose only edits are account details elsewhere in the file).

## Stage B erratum

`records/stage_b_2026-12-04/STAGE_B_ERRATUM_1_2026-12-04.md` and its `.sha256` ship unchanged. The erratum corrects only a time stamp in Stage B amendment 1 (written about 4:04 PM ET, not 4:40 PM ET).

## Seal comment that still holds an internal name

`records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` contains an internal assistant name in a comment line. Because seals ship unchanged, it was not edited.
