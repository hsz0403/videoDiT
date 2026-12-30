# GPU launches

The idle column lists cards that met the memory and utilization requirement at dispatch. Assigned cards also passed the quiet period. Times include model loading and failed processes. The phase logs give the full memory snapshots and identifiers.

|Launch (UTC)|Phase|Work|Devices|Idle|Seconds|GPU h|Units completed|Exit|
|---|---|---|---|---|---:|---:|---:|---:|
|2026-12-29T164230.959529-explained-generate-0|explained|generate|[0]|[0]|6608.9|1.8358|43|0|
|2026-12-29T165854.377641-explained-generate-7|explained|generate|[7]|[7]|5735.6|1.5932|37|0|
|2026-12-29T183634.926816-explained-track-0|explained|track|[0]|[0, 7]|537.0|0.1492|40|0|
|2026-12-29T183635.104400-explained-track-7|explained|track|[7]|[0, 7]|536.8|0.1491|40|0|
|2026-12-29T184850.810840-zero-generate-0|zero|generate|[0]|[0, 7]|280.0|0.0778|1|0|
|2026-12-29T185604.855215-features-cache-0|features|cache|[0]|[0, 2]|1175.5|0.3265|677|0|
|2026-12-29T185605.024409-features-cache-2|features|cache|[2]|[0, 2]|1175.4|0.3265|571|0|
|2026-12-29T191857.913536-N1-6000|first6000|N1|[0, 2]|[0, 2]|18763.2|10.4240|6000|0|
|2026-12-29T194814.363044-W1-6000|first6000|W1|[1]|[1, 6]|37560.7|10.4335|6000|0|
|2026-12-29T194915.426639-N2-6000|first6000|N2|[6]|[6]|37499.6|10.4166|6000|0|
|2026-12-29T201319.038540-W2-6000|first6000|W2|[7]|[7]|16264.8|4.5180|2600|0|
|2026-12-30T004650.868436-W2-6000|first6000|W2|[7]|[7]|5023.6|1.3955|800|0|
|2026-12-30T021302.097589-W2-6000|first6000|W2|[7]|[7]|16286.6|4.5241|2600|0|
|2026-12-30T065433.758406-taught6000-generate-1|taught6000|generate|[1]|[1, 2, 6, 7]|4859.2|1.3498|28|0|
|2026-12-30T065434.023441-taught6000-generate-2|taught6000|generate|[2]|[1, 2, 6, 7]|4859.0|1.3497|28|0|
|2026-12-30T065434.169106-taught6000-generate-6|taught6000|generate|[6]|[1, 2, 6, 7]|4868.8|1.3525|28|0|
|2026-12-30T065434.311476-taught6000-generate-7|taught6000|generate|[7]|[1, 2, 6, 7]|4863.7|1.3510|28|0|
|2026-12-30T081750.426492-taught6000-track-1|taught6000|track|[1]|[1, 2, 6, 7]|393.8|0.1094|28|0|
|2026-12-30T081750.706561-taught6000-track-2|taught6000|track|[2]|[1, 2, 6, 7]|393.5|0.1093|28|0|
|2026-12-30T081750.949192-taught6000-track-6|taught6000|track|[6]|[1, 2, 6, 7]|393.3|0.1092|28|0|
|2026-12-30T081751.160808-taught6000-track-7|taught6000|track|[7]|[1, 2, 6, 7]|388.0|0.1078|28|0|
|2026-12-30T082752.380965-base-generate-1|base|generate|[1]|[1, 2, 6, 7]|7634.4|2.1207|48|0|
|2026-12-30T082752.595255-base-generate-2|base|generate|[2]|[1, 2, 6, 7]|7639.2|2.1220|48|0|
|2026-12-30T082752.745012-base-generate-6|base|generate|[6]|[1, 2, 6, 7]|7659.1|2.1275|48|0|
|2026-12-30T082752.889494-base-generate-7|base|generate|[7]|[1, 2, 6, 7]|7648.9|2.1247|48|0|
|2026-12-30T103741.191751-base-track-1|base|track|[1]|[1, 2, 6, 7]|643.0|0.1786|48|0|
|2026-12-30T103741.360226-base-track-2|base|track|[2]|[1, 2, 6, 7]|642.8|0.1786|48|0|
|2026-12-30T103741.557305-base-track-6|base|track|[6]|[1, 2, 6, 7]|642.6|0.1785|47|0|
|2026-12-30T103741.756450-base-track-7|base|track|[7]|[1, 2, 6, 7]|652.4|0.1812|49|0|
|2026-12-30T105222.276666-first-generate-1|first|generate|[1]|[1, 2, 6, 7]|13538.5|3.7607|80|0|
|2026-12-30T105222.583247-first-generate-2|first|generate|[2]|[1, 2, 6, 7]|13508.1|3.7523|80|0|
|2026-12-30T105222.755717-first-generate-6|first|generate|[6]|[1, 2, 6, 7]|13543.0|3.7619|80|0|
|2026-12-30T105222.969019-first-generate-7|first|generate|[7]|[1, 2, 6, 7]|13557.8|3.7661|80|0|
|2026-12-30T144034.181681-first-track-1|first|track|[1]|[1, 2, 6, 7]|904.1|0.2511|69|0|
|2026-12-30T144034.342845-first-track-2|first|track|[2]|[1, 2, 6, 7]|904.0|0.2511|69|0|
|2026-12-30T144034.485654-first-track-6|first|track|[6]|[1, 2, 6, 7]|903.8|0.2511|69|0|
|2026-12-30T144034.666152-first-track-7|first|track|[7]|[1, 2, 6, 7]|903.6|0.2510|69|0|
|2026-12-30T144550.305678-first-track-3|first|track|[3]|[3]|588.0|0.1633|44|0|
|2026-12-30T145933.470006-N3-6000|later6000|N3|[1, 2]|[1, 2, 3, 6, 7]|3167.4|1.7597|1000|0|
|2026-12-30T145933.773588-W3-6000|later6000|W3|[3, 6]|[1, 2, 3, 6, 7]|18822.4|10.4569|6000|0|
|2026-12-30T155448.668428-N3-6000|later6000|N3|[1, 2]|[1, 2]|15704.7|8.7248|5000|0|
|2026-12-30T201910.098852-taught_later-generate-1|taught_later|generate|[1]|[1, 2, 3, 6]|2426.7|0.6741|14|0|
|2026-12-30T201910.423873-taught_later-generate-2|taught_later|generate|[2]|[1, 2, 3, 6]|2411.3|0.6698|14|0|
|2026-12-30T201910.689816-taught_later-generate-3|taught_later|generate|[3]|[1, 2, 3, 6]|2421.1|0.6725|14|0|
|2026-12-30T201910.845669-taught_later-generate-6|taught_later|generate|[6]|[1, 2, 3, 6]|2415.9|0.6711|14|0|
|2026-12-30T210141.257606-taught_later-track-1|taught_later|track|[1]|[1, 2, 3, 6]|211.1|0.0587|14|0|
|2026-12-30T210141.412605-taught_later-track-2|taught_later|track|[2]|[1, 2, 3, 6]|211.0|0.0586|14|0|
|2026-12-30T210141.563864-taught_later-track-3|taught_later|track|[3]|[1, 2, 3, 6]|210.8|0.0586|14|0|
|2026-12-30T210141.805445-taught_later-track-6|taught_later|track|[6]|[1, 2, 3, 6]|210.6|0.0585|14|0|
|2026-12-30T210830.088205-later-generate-1|later|generate|[1]|[1, 2, 3, 6]|6788.1|1.8856|40|0|
|2026-12-30T210830.286955-later-generate-2|later|generate|[2]|[1, 2, 3, 6]|6742.9|1.8730|40|0|
|2026-12-30T210830.499783-later-generate-3|later|generate|[3]|[1, 2, 3, 6]|6757.7|1.8771|40|0|
|2026-12-30T210830.718372-later-generate-6|later|generate|[6]|[1, 2, 3, 6]|6737.5|1.8715|40|0|
|2026-12-30T230348.440343-later-track-1|later|track|[1]|[1]|2095.6|0.5821|160|0|
