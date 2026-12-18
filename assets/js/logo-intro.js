// The animated Revolution Fuel logo on the front page, run by assets/js/home-intro.js.
// Designed in the Fill Lab (brand/04_Animated_logo/revolution-fuel-intro_fill-lab.html); John's settings
// of 6 Dec 2026. On the dev site the settings can be adjusted live: assets/js/logo-tuner.js.
//
// Two layers in the same 636 × 173 lockup space (markup in scripts/home_page.py):
//  - the propeller (.hi-prop): its own graphics layer, turned with a CSS transform. It spins up from
//    rest under script control, then the spin is handed to a Web Animation, so it stays perfectly
//    smooth however busy the page gets (Mapbox starting up, for instance) and costs nothing after;
//  - the lettering (#introLogo).
// The purple haze behind is a plain CSS layer (.hi-haze). render(t) is a pure function of time and
// the settings, and only writes attributes whose values change.
/* ==================== logo geometry (brand/04_Animated_logo/logo-data.js, from the brand EPS) ==================== */
const HUB={x:85.45,y:85.14};
const PROP_D="M 63.02 1.14 C 55.52 2.58 47.26 5.99 41.64 9.97 C 37.48 12.91 31.8 19.31 29.67 23.44 C 22.01 38.3 25.87 49.36 43.53 63.11 C 46.99 65.81 50.27 68.18 50.81 68.38 C 51.35 68.58 52.54 69.28 53.45 69.93 C 55.59 71.46 69.61 78.83 73.47 80.45 C 75.1 81.14 76.43 81.89 76.43 82.12 C 76.43 83.38 61.36 83.75 52.73 82.7 C 45.04 81.77 36.72 79.9 33.08 78.29 C 26.36 75.31 24.14 74.2 18.68 71.08 C 9.72 65.96 8.71 65.59 6.86 66.61 C 5.16 67.55 3.36 71 1.79 76.31 C 1.03 78.86 0.74 82.3 0.73 88.85 C 0.71 99.02 1.85 104.62 5.5 112.32 C 8.1 117.79 14.21 124.52 18.96 127.14 C 22.25 128.95 23.21 129.17 27.87 129.17 C 37.04 129.17 45.17 125.23 57.64 114.76 C 62.46 110.71 71.92 101.28 76.27 96.18 C 79.82 92.03 80.41 91.74 79.88 94.41 C 78.11 103.34 73.35 116.27 68.81 124.46 C 63.87 133.37 60.69 137.29 49.71 148.04 C 43.63 154 43.04 155 44.21 157.35 C 46.97 162.88 55.07 167.71 67.39 171.18 C 69.3 171.72 73.64 172.05 78.62 172.04 C 85.36 172.02 87.46 171.77 91.07 170.53 C 99.32 167.72 105.92 161.86 108.06 155.46 C 112.07 143.4 106.81 123.44 92.96 98.21 C 91.42 95.39 90.16 92.95 90.16 92.77 C 90.16 92.11 92.46 93.36 97.02 96.48 C 103.83 101.17 107.22 104.11 113.86 111.07 C 120.55 118.09 125.88 125.95 129.53 134.2 C 134.8 146.1 135.95 147.88 138.37 147.86 C 142.35 147.82 149.85 141.81 155.27 134.33 C 159.02 129.14 160.6 126.09 162.83 119.75 C 165.2 112.99 166.06 105.66 165.07 100.54 C 163.56 92.68 161.86 89.1 157.94 85.53 C 155.34 83.17 154.37 82.55 150.66 80.92 C 140.79 76.57 121.61 76.78 99.82 81.46 C 98.11 81.84 95.93 82.3 94.99 82.5 C 92.34 83.07 92.95 82.05 97.5 78.33 C 110.32 67.87 122.59 61.33 135.07 58.34 C 141.61 56.77 148.59 55.64 152.08 55.6 C 153.53 55.59 155.7 55.07 156.9 54.47 C 158.88 53.47 159.11 53.09 159.28 50.34 C 159.72 43.21 154.24 32.68 145.43 23.7 C 137.86 16 131.59 12.62 122.2 11.18 C 109.41 9.21 100.71 16.07 94.02 33.38 C 91.93 38.8 88.91 50.89 87.75 58.54 C 86.03 69.79 85.79 71.69 85.79 73.91 C 85.79 78.47 84.56 76.64 81.29 67.24 C 77.52 56.36 75.81 46.15 75.81 34.43 C 75.81 26.43 76.11 22.98 77.35 16.64 C 79.91 3.54 79.77 2.6 75.04 1.14 C 71.3 -0.01 68.98 -0.01 63.02 1.14 Z";
const BLADES_CW=[{"d": "M 76.43,82.12 C 76.43,83.38 61.36,83.75 52.73,82.7 C 45.04,81.77 36.72,79.9 33.08,78.29 C 26.36,75.31 24.14,74.2 18.68,71.08 C 9.72,65.96 8.71,65.59 6.86,66.61 C 5.16,67.55 3.36,71 1.79,76.31 C 1.03,78.86 0.74,82.3 0.73,88.85 C 0.71,99.02 1.85,104.62 5.5,112.32 C 8.1,117.79 14.21,124.52 18.96,127.14 C 22.25,128.95 23.21,129.17 27.87,129.17 C 37.04,129.17 45.17,125.23 57.64,114.76 C 62.46,110.71 71.92,101.28 76.27,96.18 C 79.82,92.03 80.41,91.74 79.88,94.41", "len": 217.87}, {"d": "M 79.88,94.41 C 78.11,103.34 73.35,116.27 68.81,124.46 C 63.87,133.37 60.69,137.29 49.71,148.04 C 43.63,154 43.04,155 44.21,157.35 C 46.97,162.88 55.07,167.71 67.39,171.18 C 69.3,171.72 73.64,172.05 78.62,172.04 C 85.36,172.02 87.46,171.77 91.07,170.53 C 99.32,167.72 105.92,161.86 108.06,155.46 C 112.07,143.4 106.81,123.44 92.96,98.21 C 91.42,95.39 90.16,92.95 90.16,92.77", "len": 215.97}, {"d": "M 90.16,92.77 C 90.16,92.11 92.46,93.36 97.02,96.48 C 103.83,101.17 107.22,104.11 113.86,111.07 C 120.55,118.09 125.88,125.95 129.53,134.2 C 134.8,146.1 135.95,147.88 138.37,147.86 C 142.35,147.82 149.85,141.81 155.27,134.33 C 159.02,129.14 160.6,126.09 162.83,119.75 C 165.2,112.99 166.06,105.66 165.07,100.54 C 163.56,92.68 161.86,89.1 157.94,85.53 C 155.34,83.17 154.37,82.55 150.66,80.92 C 140.79,76.57 121.61,76.78 99.82,81.46 C 98.11,81.84 95.93,82.3 94.99,82.5", "len": 215.6}, {"d": "M 94.99,82.5 C 92.34,83.07 92.95,82.05 97.5,78.33 C 110.32,67.87 122.59,61.33 135.07,58.34 C 141.61,56.77 148.59,55.64 152.08,55.6 C 153.53,55.59 155.7,55.07 156.9,54.47 C 158.88,53.47 159.11,53.09 159.28,50.34 C 159.72,43.21 154.24,32.68 145.43,23.7 C 137.86,16 131.59,12.62 122.2,11.18 C 109.41,9.21 100.71,16.07 94.02,33.38 C 91.93,38.8 88.91,50.89 87.75,58.54 C 86.03,69.79 85.79,71.69 85.79,73.91", "len": 216.41}, {"d": "M 85.79,73.91 C 85.79,78.47 84.56,76.64 81.29,67.24 C 77.52,56.36 75.81,46.15 75.81,34.43 C 75.81,26.43 76.11,22.98 77.35,16.64 C 79.91,3.54 79.77,2.6 75.04,1.14 C 71.3,-0.01 68.98,-0.01 63.02,1.14 C 55.52,2.58 47.26,5.99 41.64,9.97 C 37.48,12.91 31.8,19.31 29.67,23.44 C 22.01,38.3 25.87,49.36 43.53,63.11 C 46.99,65.81 50.27,68.18 50.81,68.38 C 51.35,68.58 52.54,69.28 53.45,69.93 C 55.59,71.46 69.61,78.83 73.47,80.45 C 75.1,81.14 76.43,81.89 76.43,82.12", "len": 220.22}];
const BLADES_CCW=[{"d": "M 79.88,94.41 C 80.41,91.74 79.82,92.03 76.27,96.18 C 71.92,101.28 62.46,110.71 57.64,114.76 C 45.17,125.23 37.04,129.17 27.87,129.17 C 23.21,129.17 22.25,128.95 18.96,127.14 C 14.21,124.52 8.1,117.79 5.5,112.32 C 1.85,104.62 0.71,99.02 0.73,88.85 C 0.74,82.3 1.03,78.86 1.79,76.31 C 3.36,71 5.16,67.55 6.86,66.61 C 8.71,65.59 9.72,65.96 18.68,71.08 C 24.14,74.2 26.36,75.31 33.08,78.29 C 36.72,79.9 45.04,81.77 52.73,82.7 C 61.36,83.75 76.43,83.38 76.43,82.12", "len": 217.87}, {"d": "M 90.16,92.77 C 90.16,92.95 91.42,95.39 92.96,98.21 C 106.81,123.44 112.07,143.4 108.06,155.46 C 105.92,161.86 99.32,167.72 91.07,170.53 C 87.46,171.77 85.36,172.02 78.62,172.04 C 73.64,172.05 69.3,171.72 67.39,171.18 C 55.07,167.71 46.97,162.88 44.21,157.35 C 43.04,155 43.63,154 49.71,148.04 C 60.69,137.29 63.87,133.37 68.81,124.46 C 73.35,116.27 78.11,103.34 79.88,94.41", "len": 215.97}, {"d": "M 94.99,82.5 C 95.93,82.3 98.11,81.84 99.82,81.46 C 121.61,76.78 140.79,76.57 150.66,80.92 C 154.37,82.55 155.34,83.17 157.94,85.53 C 161.86,89.1 163.56,92.68 165.07,100.54 C 166.06,105.66 165.2,112.99 162.83,119.75 C 160.6,126.09 159.02,129.14 155.27,134.33 C 149.85,141.81 142.35,147.82 138.37,147.86 C 135.95,147.88 134.8,146.1 129.53,134.2 C 125.88,125.95 120.55,118.09 113.86,111.07 C 107.22,104.11 103.83,101.17 97.02,96.48 C 92.46,93.36 90.16,92.11 90.16,92.77", "len": 215.6}, {"d": "M 85.79,73.91 C 85.79,71.69 86.03,69.79 87.75,58.54 C 88.91,50.89 91.93,38.8 94.02,33.38 C 100.71,16.07 109.41,9.21 122.2,11.18 C 131.59,12.62 137.86,16 145.43,23.7 C 154.24,32.68 159.72,43.21 159.28,50.34 C 159.11,53.09 158.88,53.47 156.9,54.47 C 155.7,55.07 153.53,55.59 152.08,55.6 C 148.59,55.64 141.61,56.77 135.07,58.34 C 122.59,61.33 110.32,67.87 97.5,78.33 C 92.95,82.05 92.34,83.07 94.99,82.5", "len": 216.41}, {"d": "M 76.43,82.12 C 76.43,81.89 75.1,81.14 73.47,80.45 C 69.61,78.83 55.59,71.46 53.45,69.93 C 52.54,69.28 51.35,68.58 50.81,68.38 C 50.27,68.18 46.99,65.81 43.53,63.11 C 25.87,49.36 22.01,38.3 29.67,23.44 C 31.8,19.31 37.48,12.91 41.64,9.97 C 47.26,5.99 55.52,2.58 63.02,1.14 C 68.98,-0.01 71.3,-0.01 75.04,1.14 C 79.77,2.6 79.91,3.54 77.35,16.64 C 76.11,22.98 75.81,26.43 75.81,34.43 C 75.81,46.15 77.52,56.36 81.29,67.24 C 84.56,76.64 85.79,78.47 85.79,73.91", "len": 220.22}];
const LETTERS=[{"id": "g0", "ch": "R", "d": "M 207.54 79.85 L 207.54 15.57 L 235.28 15.57 C 240.05 15.57 244.23 16.43 247.8 18.17 C 251.38 19.91 254.16 22.41 256.15 25.67 C 258.14 28.94 259.13 32.85 259.13 37.41 C 259.13 42.02 258.11 45.9 256.06 49.06 C 254.03 52.21 251.17 54.6 247.49 56.21 C 243.83 57.82 239.55 58.63 234.66 58.63 L 218.09 58.63 L 218.09 45.07 L 231.14 45.07 C 233.19 45.07 234.94 44.82 236.38 44.32 C 237.84 43.79 238.96 42.97 239.74 41.84 C 240.54 40.71 240.93 39.23 240.93 37.41 C 240.93 35.57 240.54 34.07 239.74 32.93 C 238.96 31.75 237.84 30.89 236.38 30.35 C 234.94 29.79 233.19 29.5 231.14 29.5 L 224.99 29.5 L 224.99 79.85 Z M 245.2 50.34 L 261.27 79.85 L 242.31 79.85 L 226.62 50.34 Z", "x0": 207.5, "x1": 261.3, "y0": 15.6, "y1": 79.8, "word": 0}, {"id": "g1", "ch": "e", "d": "M 284.47 80.73 C 279.32 80.73 274.88 79.74 271.16 77.78 C 267.46 75.79 264.6 72.94 262.59 69.24 C 260.61 65.52 259.61 61.06 259.61 55.87 C 259.61 50.89 260.61 46.54 262.62 42.81 C 264.63 39.09 267.47 36.19 271.13 34.12 C 274.79 32.05 279.11 31.01 284.09 31.01 C 287.73 31.01 291.03 31.57 293.98 32.7 C 296.93 33.84 299.45 35.48 301.54 37.63 C 303.63 39.77 305.24 42.36 306.37 45.41 C 307.5 48.47 308.07 51.91 308.07 55.74 L 308.07 59.76 L 265.01 59.76 L 265.01 50.22 L 292.12 50.22 C 292.11 48.84 291.75 47.62 291.06 46.58 C 290.39 45.51 289.48 44.68 288.33 44.1 C 287.2 43.49 285.91 43.19 284.47 43.19 C 283.07 43.19 281.78 43.49 280.61 44.1 C 279.43 44.68 278.49 45.5 277.78 46.55 C 277.09 47.59 276.73 48.82 276.68 50.22 L 276.68 60.51 C 276.68 62.06 277.01 63.44 277.66 64.66 C 278.3 65.87 279.23 66.82 280.45 67.51 C 281.66 68.2 283.13 68.55 284.84 68.55 C 286.04 68.55 287.12 68.38 288.11 68.05 C 289.11 67.71 289.97 67.23 290.68 66.6 C 291.39 65.95 291.91 65.18 292.25 64.28 L 308.07 64.28 C 307.52 67.63 306.24 70.54 304.21 73 C 302.18 75.45 299.49 77.36 296.14 78.72 C 292.82 80.05 288.92 80.73 284.47 80.73 Z", "x0": 259.6, "x1": 308.1, "y0": 31.0, "y1": 80.7, "word": 0}, {"id": "g2", "ch": "v", "d": "M 358.09 31.64 L 341.9 79.85 L 321.81 79.85 L 305.62 31.64 L 323.82 31.64 L 331.61 63.53 L 332.11 63.53 L 339.89 31.64 Z", "x0": 305.6, "x1": 358.1, "y0": 31.6, "y1": 79.8, "word": 0}, {"id": "g3", "ch": "o", "d": "M 380.36 80.73 C 375.12 80.73 370.65 79.69 366.93 77.62 C 363.2 75.53 360.34 72.62 358.36 68.89 C 356.37 65.15 355.38 60.8 355.38 55.87 C 355.38 50.93 356.37 46.6 358.36 42.87 C 360.34 39.13 363.2 36.22 366.93 34.15 C 370.65 32.05 375.12 31.01 380.36 31.01 C 385.59 31.01 390.06 32.05 393.79 34.15 C 397.51 36.22 400.37 39.13 402.36 42.87 C 404.34 46.6 405.34 50.93 405.34 55.87 C 405.34 60.8 404.34 65.15 402.36 68.89 C 400.37 72.62 397.51 75.53 393.79 77.62 C 390.06 79.69 385.59 80.73 380.36 80.73 Z M 380.48 67.92 C 381.95 67.92 383.21 67.43 384.28 66.45 C 385.35 65.46 386.17 64.06 386.76 62.24 C 387.34 60.42 387.64 58.25 387.64 55.74 C 387.64 53.21 387.34 51.04 386.76 49.25 C 386.17 47.43 385.35 46.02 384.28 45.04 C 383.21 44.05 381.95 43.56 380.48 43.56 C 378.93 43.56 377.61 44.05 376.5 45.04 C 375.39 46.02 374.54 47.43 373.95 49.25 C 373.37 51.04 373.07 53.21 373.07 55.74 C 373.07 58.25 373.37 60.42 373.95 62.24 C 374.54 64.06 375.39 65.46 376.5 66.45 C 377.61 67.43 378.93 67.92 380.48 67.92 Z", "x0": 355.4, "x1": 405.3, "y0": 31.0, "y1": 80.7, "word": 0}, {"id": "g4", "ch": "l", "d": "M 407.95 15.57 L 425.27 15.57 L 425.27 79.85 L 407.95 79.85 Z", "x0": 407.9, "x1": 425.3, "y0": 15.6, "y1": 79.8, "word": 0}, {"id": "g5", "ch": "u", "d": "M 460.94 58.75 L 460.94 31.64 L 478.26 31.64 L 478.26 79.85 L 461.82 79.85 L 461.82 70.68 L 461.31 70.68 C 460.27 73.76 458.44 76.16 455.82 77.9 C 453.21 79.62 450.1 80.48 446.5 80.48 C 443.13 80.48 440.18 79.7 437.65 78.15 C 435.14 76.61 433.18 74.47 431.78 71.75 C 430.4 69.03 429.7 65.91 429.68 62.39 L 429.68 31.64 L 447 31.64 L 447 58.75 C 447.02 61.14 447.63 63.01 448.82 64.37 C 450.04 65.73 451.73 66.41 453.91 66.41 C 455.35 66.41 456.6 66.11 457.64 65.5 C 458.71 64.88 459.53 64 460.09 62.87 C 460.68 61.71 460.96 60.34 460.94 58.75 Z", "x0": 429.7, "x1": 478.3, "y0": 31.6, "y1": 80.5, "word": 0}, {"id": "g6", "ch": "t", "d": "M 511.4 31.64 L 511.4 44.19 L 479.64 44.19 L 479.64 31.64 Z M 485.79 20.09 L 503.11 20.09 L 503.11 64.34 C 503.11 65.01 503.23 65.58 503.46 66.04 C 503.69 66.48 504.05 66.81 504.53 67.04 C 505.01 67.25 505.63 67.36 506.38 67.36 C 506.9 67.36 507.51 67.29 508.2 67.17 C 508.91 67.04 509.43 66.94 509.77 66.85 L 512.28 79.03 C 511.5 79.26 510.4 79.54 508.95 79.88 C 507.53 80.21 505.84 80.43 503.87 80.54 C 499.89 80.75 496.55 80.34 493.86 79.31 C 491.16 78.27 489.13 76.62 487.77 74.39 C 486.41 72.15 485.75 69.34 485.79 65.97 Z", "x0": 479.6, "x1": 512.3, "y0": 20.1, "y1": 80.7, "word": 0}, {"id": "g7", "ch": "i", "d": "M 514.05 79.85 L 514.05 31.64 L 531.38 31.64 L 531.38 79.85 Z M 522.71 26.61 C 520.37 26.61 518.36 25.84 516.69 24.29 C 515.02 22.74 514.18 20.88 514.18 18.7 C 514.18 16.53 515.02 14.67 516.69 13.12 C 518.36 11.57 520.37 10.8 522.71 10.8 C 525.08 10.8 527.09 11.57 528.74 13.12 C 530.41 14.67 531.25 16.53 531.25 18.7 C 531.25 20.88 530.41 22.74 528.74 24.29 C 527.09 25.84 525.08 26.61 522.71 26.61 Z", "x0": 514.1, "x1": 531.4, "y0": 10.8, "y1": 79.8, "word": 0}, {"id": "g8", "ch": "o", "d": "M 559.01 80.73 C 553.78 80.73 549.3 79.69 545.57 77.62 C 541.85 75.53 539 72.62 537.01 68.89 C 535.02 65.15 534.02 60.8 534.02 55.87 C 534.02 50.93 535.02 46.6 537.01 42.87 C 539 39.13 541.85 36.22 545.57 34.15 C 549.3 32.05 553.78 31.01 559.01 31.01 C 564.24 31.01 568.71 32.05 572.44 34.15 C 576.16 36.22 579.02 39.13 581.01 42.87 C 583 46.6 583.99 50.93 583.99 55.87 C 583.99 60.8 583 65.15 581.01 68.89 C 579.02 72.62 576.16 75.53 572.44 77.62 C 568.71 79.69 564.24 80.73 559.01 80.73 Z M 559.13 67.92 C 560.59 67.92 561.86 67.43 562.93 66.45 C 564 65.46 564.82 64.06 565.41 62.24 C 566 60.42 566.29 58.25 566.29 55.74 C 566.29 53.21 566 51.04 565.41 49.25 C 564.82 47.43 564 46.02 562.93 45.04 C 561.86 44.05 560.59 43.56 559.13 43.56 C 557.59 43.56 556.25 44.05 555.15 45.04 C 554.04 46.02 553.19 47.43 552.61 49.25 C 552.02 51.04 551.73 53.21 551.73 55.74 C 551.73 58.25 552.02 60.42 552.61 62.24 C 553.19 64.06 554.04 65.46 555.15 66.45 C 556.25 67.43 557.59 67.92 559.13 67.92 Z", "x0": 534.0, "x1": 584.0, "y0": 31.0, "y1": 80.7, "word": 0}, {"id": "g9", "ch": "n", "d": "M 603.93 52.73 L 603.93 79.85 L 586.6 79.85 L 586.6 31.64 L 603.04 31.64 L 603.04 40.8 L 603.55 40.8 C 604.59 37.75 606.43 35.35 609.07 33.61 C 611.73 31.88 614.82 31.01 618.36 31.01 C 621.77 31.01 624.73 31.79 627.24 33.36 C 629.77 34.91 631.73 37.05 633.11 39.77 C 634.51 42.48 635.2 45.59 635.18 49.09 L 635.18 79.85 L 617.86 79.85 L 617.86 52.73 C 617.88 50.34 617.27 48.47 616.04 47.11 C 614.82 45.75 613.13 45.07 610.95 45.07 C 609.53 45.07 608.29 45.38 607.22 46.01 C 606.17 46.62 605.37 47.5 604.8 48.65 C 604.23 49.78 603.95 51.14 603.93 52.73 Z", "x0": 586.6, "x1": 635.2, "y0": 31.0, "y1": 79.8, "word": 0}, {"id": "g10", "ch": "F", "d": "M 207.54 99.74 L 244.73 99.74 L 244.73 105.02 L 207.54 105.02 Z M 207.54 105.02 L 213.41 105.02 L 213.41 129.21 L 207.54 129.21 Z M 207.54 129.21 L 241.81 129.21 L 241.81 134.49 L 207.54 134.49 Z M 207.54 134.49 L 213.41 134.49 L 213.41 164.02 L 207.54 164.02 Z", "x0": 207.5, "x1": 244.7, "y0": 99.7, "y1": 164.0, "word": 1}, {"id": "g11", "ch": "u", "d": "M 281.35 145.6 L 281.35 115.81 L 286.94 115.81 L 286.94 164.02 L 281.35 164.02 L 281.35 156.02 L 280.91 156.02 C 279.78 158.49 277.99 160.55 275.55 162.2 C 273.1 163.84 270.11 164.65 266.57 164.65 C 263.5 164.65 260.77 163.98 258.38 162.64 C 255.99 161.28 254.12 159.29 252.76 156.68 C 251.4 154.06 250.72 150.85 250.72 147.04 L 250.72 115.81 L 256.31 115.81 L 256.31 146.7 C 256.31 150.46 257.42 153.5 259.63 155.8 C 261.85 158.08 264.7 159.22 268.17 159.22 C 270.35 159.22 272.44 158.7 274.45 157.65 C 276.46 156.61 278.11 155.08 279.41 153.07 C 280.7 151.04 281.35 148.55 281.35 145.6 Z", "x0": 250.7, "x1": 286.9, "y0": 115.8, "y1": 164.7, "word": 1}, {"id": "g12", "ch": "e", "d": "M 316.8 165.03 C 312.3 165.03 308.41 163.98 305.12 161.89 C 301.84 159.78 299.3 156.86 297.5 153.13 C 295.72 149.39 294.83 145.08 294.83 140.2 C 294.83 135.35 295.72 131.04 297.5 127.27 C 299.3 123.48 301.78 120.52 304.93 118.39 C 308.12 116.23 311.79 115.16 315.95 115.16 C 318.57 115.16 321.09 115.64 323.52 116.6 C 325.94 117.54 328.12 118.99 330.04 120.96 C 331.99 122.91 333.53 125.37 334.66 128.34 C 335.79 131.29 336.35 134.78 336.35 138.82 L 336.35 141.58 L 298.69 141.58 L 298.69 136.66 L 330.64 136.66 C 330.64 133.56 330.01 130.77 328.75 128.3 C 327.52 125.82 325.8 123.85 323.58 122.41 C 321.38 120.96 318.84 120.24 315.95 120.24 C 312.89 120.24 310.21 121.05 307.89 122.69 C 305.56 124.32 303.74 126.47 302.43 129.15 C 301.13 131.83 300.47 134.76 300.45 137.94 L 300.45 140.89 C 300.45 144.72 301.11 148.07 302.43 150.93 C 303.77 153.78 305.66 155.99 308.11 157.56 C 310.55 159.13 313.45 159.91 316.8 159.91 C 319.08 159.91 321.08 159.55 322.79 158.84 C 324.53 158.13 325.98 157.18 327.16 155.99 C 328.35 154.77 329.25 153.45 329.86 152 L 335.16 153.73 C 334.43 155.76 333.22 157.63 331.55 159.35 C 329.89 161.06 327.82 162.45 325.34 163.49 C 322.87 164.52 320.02 165.03 316.8 165.03 Z", "x0": 294.8, "x1": 336.4, "y0": 115.2, "y1": 165.0, "word": 1}, {"id": "g13", "ch": "l", "d": "M 344.24 99.74 L 349.83 99.74 L 349.83 164.02 L 344.24 164.02 Z", "x0": 344.2, "x1": 349.8, "y0": 99.7, "y1": 164.0, "word": 1}];

/* ==================== settings ==================== */
// One clock for everything: the propeller. One turn is one bar of five beats, one beat per blade, so at
// 2.4 s per turn a beat is 0.48 s. Every timing below is in beats, so changing the tempo keeps every
// relationship. The propeller sits exactly in its logo position on every bar line (a whole number of turns)
// and a whole blade on from it on every beat; the big moments land on bar lines.
//   Bar 1  Draw   beats 0–5    the outline draws in, Revolution opens from the middle, the propeller spins up
//   Bar 2  Fill   beats 5–10   the fill fades in, Fuel stamps on beat 7, the propeller warms to gold
//   Bar 3  Shine  beats 10–15  the light pass; the camera settles on the bar line
//   World  (front page) the globe fades in from the first bar line from beat 5 once Mapbox is ready, over two bars
export const DEFAULTS = {
  turn: 2.4,                              // tempo: seconds per propeller turn (one bar of five beats)
  outlineIn:  { start: 0, dur: 5 },       // the outline draws in over bar 1, closing on the bar line
  outlineOut: { start: 5, dur: 4 },       // ...then draws out while the fill fades in
  fill:       { start: 5, dur: 4 },       // only used when fillTiming = 'own'
  fillStyle:  'fade',                     // 'fade' = whole propeller fades in evenly, 'radial' = soft disc grows from the hub
  fillTiming: 'outlineOut',               // 'outlineOut' = fill runs exactly while the outline draws out
  fadeEase:   'easeInOut',
  strokeWidth: 1,
  gap: 1,
  drawEdge: 'anticlockwise',
  afterIntro: 'spin',                     // 'spin' = never stop, 'settle' = ease to rest on the logo's normal orientation
  settle: 5,                              // settle: roughly how long, in beats
  textMode: 'centreStamp',                // Revolution opens from the middle outwards; Fuel stamps in
  rev:   { start: 1, dur: 4, feather: 0.5 },   // Revolution: beat 1 to the bar line; feather = soft edge, fraction of half the word
  stamp: { land: 7, drop: 0.67, scale: 1.6, flash: 0.6, overshoot: 0.03, bounce: 0.5, jolt: 0.4 },
                                          // Fuel lands on beat 7 after a two-thirds-of-a-beat drop; bounce = spring period (beats),
                                          // overshoot = fraction of size, jolt = % of logo size
  text: { start: 7.5, spread: 3.5, flash: 0.625, pop: 0.25, bloom: 0.2 },   // original letter-by-letter mode, in beats
  textOrder: 'sequential',
  // finishing effects
  polish: true,                                          // master switch, for comparing with the plain version
  spinUp: 5,                                             // beats to reach full speed: all of bar 1
  push:  { on: true, from: 0.955, dur: 15 },             // the whole logo grows from 95.5 % to 100 % over three bars
  blur:  { on: true, shutter: 0.035, ghosts: 16 },       // motion blur, like a shutter open for 0.035 s (and a zoom blur on Fuel)
  spark: { on: true, strength: 0.2, tail: 30, flare: 0.5 },// bright drawing tip, glowing tail (logo units), flare at the hub
  gold:  { on: true, start: 8, dur: 2 },                 // the propeller warms to Revolution Gold, done on the bar line
  haze:  { strength: 0.5, start: 7, dur: 5 },            // purple haze rises from Fuel's landing
  glint: { on: true, start: 10, dur: 2.5, width: 36, strength: 0.8, dim: 0.06, angle: 22 },   // light pass from the bar line
  tag:   { delay: 5, step: 1, dur: 1.5 },                // front page only: the tagline comes in one word per beat, a bar after the
                                                         // globe enters, each word over a beat and a half
  globe: { load: 2.5, at: 5, fade: 10 },                // front page only: Mapbox starts loading half way through bar 1; the globe
                                                         // enters on the first bar line from beat 5 once ready, fading in over
                                                         // two bars (John, 11 Dec: earlier and shorter; was 7.5 / 10 / 25)
  minLinePx: 1.0                                         // never draw the outline thinner than this on screen (stops shimmer on phones)
};
const clone = o => JSON.parse(JSON.stringify(o));
export const cfg = clone(DEFAULTS);
// replace every setting at once (the tuner's Reset, or saved adjustments)
export function setCfg(src){
  manual();
  for (const k of Object.keys(cfg)) delete cfg[k];
  Object.assign(cfg, clone(src));
  buildBlades();
}

/* ==================== helpers ==================== */
const NS = 'http://www.w3.org/2000/svg';
const $ = id => document.getElementById(id);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = u => u * u * (3 - 2 * u);
const EASES = {
  linear: u => u,
  easeIn: u => u * u * u,
  easeOut: u => 1 - Math.pow(1 - u, 3),
  easeInOut: u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2
};
const easeOut = EASES.easeOut, easeInOut = EASES.easeInOut;
const phase = (t, p) => p.dur > 0 ? clamp((t - p.start) / p.dur, 0, 1) : (t >= p.start ? 1 : 0);
const LOCK_C = { x: 318, y: 86.5 };              // centre of the lockup
const GOLD = [247, 191, 74];                     // Revolution Gold #F7BF4A (--rf-gold)
const BLUR_DENSITY = 0.5;                        // how solid the blur is just outside an edge
const SPARK_R = 6.5;                             // radius of the drawing tip's glow, logo units
const TAIL = [{ f: 1, w: 1.7, o: 0.32 }, { f: 0.45, w: 2.5, o: 0.42 }, { f: 0.16, w: 3.4, o: 0.6 }];
const PROP_VB = { x: -6, y: -6, w: 179, h: 185 }; // the propeller layer's viewBox (padded so strokes aren't clipped)

// write an attribute (or inline style) only when its value changes: every write makes the browser redraw
const memo = new WeakMap(), smemo = new WeakMap();
function sa(el, k, v){
  let m = memo.get(el);
  if (!m){ m = Object.create(null); memo.set(el, m); }
  if (m[k] !== v){ m[k] = v; el.setAttribute(k, v); }
}
function ss(el, k, v){
  let m = smemo.get(el);
  if (!m){ m = Object.create(null); smemo.set(el, m); }
  if (m[k] !== v){ m[k] = v; el.style[k] = v; }
}
const show = (el, on) => sa(el, 'display', on ? 'inline' : 'none');
const mk = (tag, attrs) => { const el = document.createElementNS(NS, tag); for (const k in attrs) el.setAttribute(k, attrs[k]); return el; };

/* ==================== the page's pieces ==================== */
const box = document.querySelector('.intro-logo-box');
const propEl = document.querySelector('.hi-prop');
const propSvg = propEl.querySelector('svg');
const wordSvg = $('introLogo');
const hazeEl = document.querySelector('.hi-haze');
const camM = $('liCamM'), camW = $('liCamW'), baseM = $('liBaseM'), baseW = $('liBaseW'), ghostsG = $('liGhosts');
const fillEl = $('propFill'), outlineG = $('propOutline'), rimG = $('propRim'), gapCut = $('gapCut');
const sparksG = $('liSparks'), tailsG = $('liTails'), tipsG = $('liTips'), flare = $('liFlare');
const grads = ['reveal', 'revealRim', 'revealCut'].map($);
const colourStops = [...document.querySelectorAll('#reveal stop, #revealRim stop')];
for (const g of grads){ g.setAttribute('cx', HUB.x); g.setAttribute('cy', HUB.y); }
flare.setAttribute('cx', HUB.x); flare.setAttribute('cy', HUB.y);
const R_MAX = 88 / 0.55 + 4;                    // radial fill: radius at which the solid core covers every blade tip

const letters = LETTERS.map(l => ({
  ...l, cx: (l.x0 + l.x1) / 2, cy: (l.y0 + l.y1) / 2,
  g: $('L-' + l.id), glow: $('Lg-' + l.id), sharp: $('Ls-' + l.id)
}));
const TEXT_X0 = Math.min(...LETTERS.map(l => l.x0)), TEXT_X1 = Math.max(...LETTERS.map(l => l.x0));
const REV = LETTERS.filter(l => l.word === 0), FUEL = LETTERS.filter(l => l.word === 1);
const REV_X0 = Math.min(...REV.map(l => l.x0)) - 2, REV_X1 = Math.max(...REV.map(l => l.x1)) + 2;
const REV_CX = (REV_X0 + REV_X1) / 2;
const FUEL_C = { x: (Math.min(...FUEL.map(l => l.x0)) + Math.max(...FUEL.map(l => l.x1))) / 2,
                 y: (Math.min(...FUEL.map(l => l.y0)) + Math.max(...FUEL.map(l => l.y1))) / 2 };
const revGrad = $('liRevGrad'), revStops = [...revGrad.querySelectorAll('stop')];
const FUEL_FIRST = letters.find(l => l.word === 1);

// outline: five per-blade paths (each leaves the hub, goes round the tip and returns), drawn twice (outline and
// a wider rim), plus the glowing-tail segments and tip spark of each blade. Sampled once so the tip costs nothing.
let blades = [];
function buildBlades(){
  outlineG.textContent = ''; rimG.textContent = ''; tailsG.textContent = ''; tipsG.textContent = '';
  for (const k of [outlineG, rimG]) memo.delete(k);
  const src = cfg.drawEdge === 'clockwise' ? BLADES_CW : BLADES_CCW;
  blades = src.map(b => {
    const outline = mk('path', { d: b.d }), rim = mk('path', { d: b.d, display: 'none' });
    outlineG.appendChild(outline); rimG.appendChild(rim);
    const tails = TAIL.map(() => { const p = mk('path', { d: b.d }); tailsG.appendChild(p); return p; });
    const tip = mk('circle', { r: SPARK_R, fill: 'url(#liSparkGrad)' }); tipsG.appendChild(tip);
    const N = 320, pts = samplePath(b.d, N);
    outline.setAttribute('display', 'none');
    return { len: b.len, els: [outline, rim], tails, tip, pts, N };
  });
}
// Even points along a blade outline (M then cubic C segments only), worked out in plain arithmetic.
// It used getPointAtLength, which made the browser lay out the SVG 1,600 times: about 0.2 s on a laptop
// and a full second on a phone, just as the logo started drawing (18 Dec 2026).
function samplePath(d, N){
  const v = d.match(/-?[\d.]+/g).map(Number), poly = [v[0], v[1]], acc = [0];
  for (let i = 2; i + 5 < v.length; i += 6){
    const x0 = poly[poly.length - 2], y0 = poly[poly.length - 1];
    for (let k = 1; k <= 32; k++){
      const t = k / 32, u = 1 - t, a = u * u * u, b2 = 3 * u * u * t, c = 3 * u * t * t, e = t * t * t;
      const x = a * x0 + b2 * v[i] + c * v[i + 2] + e * v[i + 4], y = a * y0 + b2 * v[i + 1] + c * v[i + 3] + e * v[i + 5];
      acc.push(acc[acc.length - 1] + Math.hypot(x - poly[poly.length - 2], y - poly[poly.length - 1]));
      poly.push(x, y);
    }
  }
  const total = acc[acc.length - 1], pts = new Float32Array(2 * N);
  for (let n = 0, j = 1; n < N; n++){
    const L = total * n / (N - 1);
    while (j < acc.length - 1 && acc[j] < L) j++;
    const f = acc[j] > acc[j - 1] ? (L - acc[j - 1]) / (acc[j] - acc[j - 1]) : 0;
    pts[2 * n] = poly[2 * j - 2] + (poly[2 * j] - poly[2 * j - 2]) * f;
    pts[2 * n + 1] = poly[2 * j - 1] + (poly[2 * j + 1] - poly[2 * j - 1]) * f;
  }
  return pts;
}
function pointAt(b, L){
  const f = clamp(L / b.len, 0, 1) * (b.N - 1);
  const i = Math.min(b.N - 2, Math.floor(f)), u = f - i, p = b.pts;
  return { x: p[2 * i] + (p[2 * i + 2] - p[2 * i]) * u, y: p[2 * i + 1] + (p[2 * i + 3] - p[2 * i + 1]) * u };
}
buildBlades();

// motion blur: copies of the solid propeller spread across the arc it turns while the "shutter" is open
const LITE = (navigator.hardwareConcurrency || 8) <= 4 || matchMedia('(max-width: 700px)').matches;
let ghosts = [];
function buildGhosts(n){
  ghostsG.textContent = ''; ghosts = [];
  for (let i = 0; i < n; i++){
    const g = mk('g', { display: 'none' });
    g.appendChild(mk('use', { href: '#propFill' }));
    ghostsG.appendChild(g); ghosts.push(g);
  }
}
const ghostCount = () => cfg.polish && cfg.blur.on ? (LITE ? Math.min(8, cfg.blur.ghosts) : cfg.blur.ghosts) : 0;

// zoom blur on Fuel as it drops: copies of the word at the larger sizes it has just passed through
const ZOOM_N = 8;
const fuelGhostsG = $('liFuelGhosts');
const fuelGhosts = Array.from({ length: ZOOM_N }, () => {
  const g = mk('g', {});
  for (const l of FUEL) g.appendChild(mk('use', { href: '#' + l.id }));
  fuelGhostsG.appendChild(g);
  return g;
});

// light pass, built once per layer: a sharp copy (lifted toward white) and a blurred halo copy of the
// finished art, each masked by a soft slanted band. R = mask region; haloBox = halo filter region.
function makeGlint(svgEl, host, hrefId, sfx, R, haloBox){
  const defs = svgEl.querySelector('defs');
  const grad = id => {
    const g = mk('linearGradient', { id, gradientUnits: 'userSpaceOnUse', x1: -300, y1: 0, x2: 936, y2: 0 });
    for (let i = 0; i < 5; i++) g.appendChild(mk('stop', { offset: 0, 'stop-color': '#fff', 'stop-opacity': 0 }));
    defs.appendChild(g); return g;
  };
  const sharp = grad('liGlintGrad' + sfx), wide = grad('liGlintGradWide' + sfx);
  const mask = (id, gid) => {
    const m = mk('mask', { id, maskUnits: 'userSpaceOnUse', x: R[0], y: R[1], width: R[2], height: R[3] });
    m.appendChild(mk('rect', { x: R[0], y: R[1], width: R[2], height: R[3], fill: 'url(#' + gid + ')' }));
    defs.appendChild(m);
  };
  mask('liGlintMask' + sfx, sharp.id); mask('liGlintMaskWide' + sfx, wide.id);
  const halo = mk('filter', { id: 'liHalation' + sfx, x: haloBox[0], y: haloBox[1], width: haloBox[2], height: haloBox[3], 'color-interpolation-filters': 'sRGB' });
  const fa = mk('feFuncA', { type: 'linear', slope: 1.8 }), ct = mk('feComponentTransfer', {});
  ct.appendChild(fa); halo.append(mk('feGaussianBlur', { stdDeviation: 3.5 }), ct); defs.appendChild(halo);
  const bright = mk('filter', { id: 'liGlintBright' + sfx, x: 0, y: 0, width: '100%', height: '100%', 'color-interpolation-filters': 'sRGB' });
  bright.appendChild(mk('feColorMatrix', { type: 'matrix', values: '0.55 0 0 0 0.45  0 0.55 0 0 0.45  0 0 0.55 0 0.45  0 0 0 1 0' }));
  defs.appendChild(bright);
  const haloUse = mk('use', { href: '#' + hrefId, filter: 'url(#liHalation' + sfx + ')', mask: 'url(#liGlintMaskWide' + sfx + ')' });
  host.append(haloUse, mk('use', { href: '#' + hrefId, filter: 'url(#liGlintBright' + sfx + ')', mask: 'url(#liGlintMask' + sfx + ')' }));
  return { host, grad: sharp, wide, stops: [...sharp.children], wideStops: [...wide.children], haloUse, haloFunc: fa };
}
const glintM = makeGlint(propSvg, $('liGlintM'), 'propFill', 'M', [-15, -15, 200, 203], ['-8%', '-8%', '116%', '116%']);
const glintW = makeGlint(wordSvg, $('liGlintW'), 'word', 'W', [190, -5, 460, 185], ['-4%', '-10%', '108%', '120%']);

// screen pixels per logo unit, from the layout width (not the flying layer's current scale)
let ppu = 1;
function measure(){ const w = box.offsetWidth; if (w > 0) ppu = w / 636; }
measure();
if (window.ResizeObserver) new ResizeObserver(() => { measure(); }).observe(box);

/* ==================== timeline: beats to seconds ==================== */
const BLADES = 5;                                       // beats per turn: one per blade
const beat = () => cfg.turn / BLADES;
const sec = b => b * beat();
const span = p => ({ start: sec(p.start), dur: sec(p.dur) });
const endOf = p => p.start + p.dur;
const outInPh = () => span(cfg.outlineIn), outOutPh = () => span(cfg.outlineOut);
const fillPhase = () => span(cfg.fillTiming === 'outlineOut' ? cfg.outlineOut : cfg.fill);
const fillEnd = () => endOf(fillPhase());
const revPhase = () => span(cfg.rev);
const stampLand = () => sec(cfg.stamp.land);
const stampStart = () => sec(cfg.stamp.land - cfg.stamp.drop);
const bouncePeriod = () => sec(cfg.stamp.bounce);
const springOn = () => cfg.polish && cfg.stamp.overshoot > 0;
const goldOn = () => cfg.polish && cfg.gold.on;
const goldPhase = () => span(cfg.gold);
const hazeOn = () => cfg.polish && cfg.haze.strength > 0;
const hazePh = () => span(cfg.haze);
const glintPhase = () => span(cfg.glint);
function lettersDone(){
  if (cfg.textMode === 'centreStamp') return Math.max(endOf(revPhase()), stampLand() + (springOn() ? 1.4 * bouncePeriod() : 0));
  return sec(cfg.text.start + cfg.text.spread + cfg.text.flash);
}
// the moment every part of the logo is in place
function logoComplete(){
  return Math.max(endOf(outInPh()), endOf(outOutPh()), fillEnd(), lettersDone(), goldOn() ? endOf(goldPhase()) : 0);
}
function letterStart(i){
  const l = LETTERS[i];
  if (cfg.textOrder === 'sequential') return sec(cfg.text.start + cfg.text.spread * i / (LETTERS.length - 1));
  return sec(cfg.text.start + cfg.text.spread * (l.x0 - TEXT_X0) / (TEXT_X1 - TEXT_X0));
}

// spin: smooth spin-up from rest (speed follows a smoothstep), then constant; 'settle' then eases to rest
// exactly on the normal orientation. Degrees turned by time t at full rate w with spin-up T:
const spinW = () => 360 / cfg.turn;
const spinUpT = () => cfg.polish ? Math.max(0, sec(cfg.spinUp)) : 0;
function turned(t, w, T){
  if (t <= 0) return 0;
  if (T > 0 && t < T){ const u = t / T; return w * T * (u * u * u - u * u * u * u / 2); }
  return w * (t - T / 2);
}
function rate(t, w, T){
  if (T > 0 && t < T){ const u = clamp(t / T, 0, 1); return w * u * u * (3 - 2 * u); }
  return t < 0 ? 0 : w;
}
// Keep-spinning mode starts the propeller turned back by the angle the spin-up "loses" against full speed
// (w·T/2), so from the end of the spin-up it is exactly where a propeller at full speed since time zero
// would be: in its logo position on every bar line, and a whole blade (72°) on from it on every beat.
const theta0 = () => -spinW() * spinUpT() / 2;
// settle: total turn = w · (tEnd − T/2 + D/3) must be a whole number of turns; nudge the rate as little as possible
function settlePlan(){
  const tEnd = logoComplete(), T = Math.min(spinUpT(), tEnd), w0 = spinW(), sd = sec(cfg.settle);
  let best = null;
  for (let k = 1; k <= 24; k++){
    let D = 3 * (360 * k / w0 - tEnd + T / 2);
    D = clamp(D, sd, sd * 1.6);
    const w = 360 * k / (tEnd - T / 2 + D / 3), err = Math.abs(w - w0);
    if (!best || err < best.err) best = { err, D, w };
  }
  return { tEnd, T, w: best.w, D: best.D, thetaS: -best.w * (tEnd - T / 2), delta: best.w * best.D / 3 };
}
function angleAt(t){
  if (cfg.afterIntro !== 'settle') return theta0() - turned(t, spinW(), spinUpT());
  const s = settlePlan();
  if (t <= s.tEnd) return -turned(t, s.w, s.T);
  return s.thetaS - s.delta * easeOut(clamp((t - s.tEnd) / s.D, 0, 1));
}
function speedAt(t){   // degrees per second
  if (cfg.afterIntro !== 'settle') return rate(t, spinW(), spinUpT());
  const s = settlePlan();
  if (t <= s.tEnd) return rate(t, s.w, s.T);
  const u = clamp((t - s.tEnd) / s.D, 0, 1);
  return s.delta * 3 * (1 - u) * (1 - u) / s.D;
}
function totalDuration(){
  let e = logoComplete();
  if (cfg.polish && cfg.glint.on) e = Math.max(e, endOf(glintPhase()));
  if (cfg.polish && cfg.push.on) e = Math.max(e, sec(cfg.push.dur));
  if (hazeOn()) e = Math.max(e, endOf(hazePh()));
  if (cfg.afterIntro === 'settle'){ const s = settlePlan(); e = Math.max(e, s.tEnd + s.D); }
  return e + 0.4;
}

/* ==================== render one frame at time t ==================== */
function goldMix(p){
  if (p <= 0) return '#fff';
  return 'rgb(' + GOLD.map(c => Math.round(255 + (c - 255) * p)).join(',') + ')';
}
function setRevFade(t){
  const half = (REV_X1 - REV_X0) / 2, f = Math.max(0.5, cfg.rev.feather * half);
  const L = half + f;                                  // the soft edge travels from the centre out past the ends
  const w = easeInOut(phase(t, revPhase())) * L;
  const peak = clamp(w / f, 0, 1), inner = Math.max(0, w - f);
  sa(revGrad, 'x1', (REV_CX - L).toFixed(2)); sa(revGrad, 'x2', (REV_CX + L).toFixed(2));
  const off = x => (0.5 + x / (2 * L)).toFixed(5);
  [[-w, 0], [-inner, peak], [inner, peak], [w, 0]].forEach(([x, o], i) => {
    sa(revStops[i], 'offset', off(x)); sa(revStops[i], 'stop-opacity', o.toFixed(4));
  });
}
function setBand(stops, x, w){                // five stops making a soft band centred on x (gradient runs −300 → 936)
  const off = v => clamp((v + 300) / 1236, 0, 1).toFixed(5);
  [[x - w, 0], [x - w / 2, 0.55], [x, 1], [x + w / 2, 0.55], [x + w, 0]].forEach(([v, o], i) => {
    sa(stops[i], 'offset', off(v)); sa(stops[i], 'stop-opacity', o.toFixed(4));
  });
}
function zoomBlur(u, s){
  // scale speed while dropping (easeIn): ds/dt = (scale − 1) · 3u² / dur; the shutter sees the sizes just passed
  const on = cfg.polish && cfg.blur.on && u > 0 && u < 1;
  show(fuelGhostsG, on);
  if (!on) return;
  const ds = (cfg.stamp.scale - 1) * 3 * u * u / Math.max(1e-3, stampLand() - stampStart()) * cfg.blur.shutter;
  const a = (1 - Math.pow(1 - 0.45, 1 / ZOOM_N)) * smooth(clamp(u / 0.8, 0, 1)) * 1.8;
  fuelGhosts.forEach((g, j) => {
    const f = (j + 1) / ZOOM_N;                        // older positions are fainter, so the streak fades out
    sa(g, 'transform', 'translate(' + FUEL_C.x + ' ' + FUEL_C.y + ') scale(' + (s + ds * f).toFixed(4) + ') translate(' + (-FUEL_C.x) + ' ' + (-FUEL_C.y) + ')');
    sa(g, 'opacity', (a * (1 - f + 0.5 / ZOOM_N)).toFixed(4));
  });
}

let still = false;          // reduced motion / no opening: the finished logo, upright and sharp
let angleOffset = 0, spinAnim = null, spinA0 = 0;

function render(t){
  const P = cfg.polish, centreStamp = cfg.textMode === 'centreStamp';

  // camera: slow push-in, and a small jolt through the whole logo when Fuel lands
  let cam = 1;
  if (P && cfg.push.on && !still){ const u = clamp(t / Math.max(1e-3, sec(cfg.push.dur)), 0, 1); cam = cfg.push.from + (1 - cfg.push.from) * (1 - Math.pow(1 - u, 2.6)); }
  if (P && centreStamp && cfg.stamp.jolt > 0 && !still){
    const tau = t - stampLand(), bp = bouncePeriod();     // the jolt rings at the same rate as Fuel's spring
    if (tau > 0) cam *= 1 - (cfg.stamp.jolt / 100) * Math.exp(-tau / (0.5 * bp)) * Math.sin(2 * Math.PI * tau / bp);
  }
  const camT = 'translate(' + LOCK_C.x + ' ' + LOCK_C.y + ') scale(' + cam.toFixed(5) + ') translate(' + (-LOCK_C.x) + ' ' + (-LOCK_C.y) + ')';
  sa(camM, 'transform', camT); sa(camW, 'transform', camT);

  // spin: the propeller layer turns about the hub (where the camera has put it)
  const hx = LOCK_C.x + cam * (HUB.x - LOCK_C.x), hy = LOCK_C.y + cam * (HUB.y - LOCK_C.y);
  ss(propEl, 'transformOrigin', ((hx - PROP_VB.x) / PROP_VB.w * 100).toFixed(4) + '% ' + ((hy - PROP_VB.y) / PROP_VB.h * 100).toFixed(4) + '%');
  let ang;
  if (spinAnim) ang = spinA0 - 360 * (Number(spinAnim.currentTime) || 0) / (cfg.turn * 1000);   // the angle on screen
  else {
    ang = still ? 0 : angleAt(t) + (cfg.afterIntro === 'spin' ? angleOffset : 0);
    ss(propEl, 'transform', 'rotate(' + ang.toFixed(3) + 'deg)');
  }

  // line weights: never thinner than minLinePx on screen
  const k = Math.max(1, cfg.minLinePx / Math.max(1e-3, cfg.strokeWidth * ppu));
  const sw = cfg.strokeWidth * k, gap = cfg.gap * k;
  sa(outlineG, 'stroke-width', sw.toFixed(3));
  sa(rimG, 'stroke-width', (2 * (gap + sw)).toFixed(3));
  sa(gapCut, 'stroke-width', (2 * gap).toFixed(3));

  // outline: the visible stretch of each blade runs from S (drained so far) to E (drawn so far)
  const pIn = phase(t, outInPh()), pOut = phase(t, outOutPh());
  const eIn = pIn > 0 ? easeInOut(pIn) : 0, eOut = pOut > 0 ? easeInOut(pOut) : 0;
  for (const b of blades){
    const E = b.len * eIn, S = b.len * eOut, vis = E - S;
    for (const el of b.els){
      if (vis <= 0.05){ show(el, false); continue; }
      show(el, true);
      sa(el, 'stroke-dasharray', vis.toFixed(2) + ' ' + (b.len * 3).toFixed(0));
      sa(el, 'stroke-dashoffset', (-S).toFixed(2));
    }
  }

  // colour: white, warming to Revolution Gold as the logo completes
  const col = goldMix(goldOn() ? smooth(phase(t, goldPhase())) : 0);
  sa(outlineG, 'stroke', col);
  for (const st of colourStops) sa(st, 'stop-color', col);

  // fill
  const pF = phase(t, fillPhase());
  if (cfg.fillStyle === 'fade'){
    // the fill, the outline's outer rim and the gap all come up together, landing on the same finished state
    const a = EASES[cfg.fadeEase](pF).toFixed(4);
    for (const g of grads) sa(g, 'r', '0.01');
    sa(fillEl, 'fill', col); sa(fillEl, 'fill-opacity', a);
    sa(rimG, 'stroke', col); sa(rimG, 'stroke-opacity', a);
    sa(gapCut, 'stroke', '#000'); sa(gapCut, 'stroke-opacity', a);
  } else {
    sa(rimG, 'stroke-opacity', '1'); sa(gapCut, 'stroke-opacity', '1');
    if (pF <= 0){
      sa(fillEl, 'fill-opacity', '0');
      for (const g of grads) sa(g, 'r', '0.01');
      sa(rimG, 'stroke', 'url(#revealRim)'); sa(gapCut, 'stroke', 'url(#revealCut)'); sa(fillEl, 'fill', 'url(#reveal)');
    } else if (pF >= 1){
      sa(fillEl, 'fill', col); sa(fillEl, 'fill-opacity', '1');
      sa(rimG, 'stroke', col); sa(gapCut, 'stroke', '#000');
    } else {
      sa(fillEl, 'fill', 'url(#reveal)'); sa(fillEl, 'fill-opacity', '1');
      sa(rimG, 'stroke', 'url(#revealRim)'); sa(gapCut, 'stroke', 'url(#revealCut)');
      const r = Math.max(0.01, R_MAX * easeOut(pF)).toFixed(2);
      for (const g of grads) sa(g, 'r', r);
    }
  }

  // motion blur: copies centred on the true position (the layer itself does the turning); each copy's opacity
  // is set so that where half of them overlap, just outside an edge, coverage is BLUR_DENSITY
  const n = ghostCount();
  if (n !== ghosts.length) buildGhosts(n);
  const fillShown = cfg.fillStyle === 'fade' ? EASES[cfg.fadeEase](pF) > 0.002 : pF > 0;
  const arc = n && !still ? speedAt(t) * cfg.blur.shutter : 0;
  const blurOn = n > 0 && fillShown && arc > 0.05;
  show(ghostsG, blurOn);
  if (blurOn){
    const a = (1 - Math.pow(1 - BLUR_DENSITY, 2 / n)).toFixed(4);
    for (let i = 0; i < n; i++){
      show(ghosts[i], true);
      sa(ghosts[i], 'transform', 'rotate(' + (arc * ((i + 0.5) / n - 0.5)).toFixed(3) + ' ' + HUB.x + ' ' + HUB.y + ')');
      sa(ghosts[i], 'opacity', a);
    }
  }

  // drawing tip: a bright point with a tapered glowing tail, riding the front of each blade's outline
  const sOn = P && cfg.spark.on && !still;
  const env = sOn && pIn > 0 && pIn < 1
    ? cfg.spark.strength * smooth(clamp(pIn / 0.05, 0, 1)) * (1 - smooth(clamp((pIn - 0.86) / 0.14, 0, 1))) : 0;
  show(sparksG, env > 0.003);
  if (env > 0.003){
    const r = (SPARK_R * (0.7 + 0.3 * cfg.spark.strength) * Math.sqrt(k)).toFixed(2);
    for (const b of blades){
      const L = b.len * eIn, pt = pointAt(b, L);
      sa(b.tip, 'cx', pt.x.toFixed(2)); sa(b.tip, 'cy', pt.y.toFixed(2)); sa(b.tip, 'r', r);
      sa(b.tip, 'opacity', Math.min(1, env).toFixed(3));
      b.tails.forEach((el, j) => {
        const seg = Math.max(0.5, Math.min(L, cfg.spark.tail * TAIL[j].f));
        sa(el, 'stroke-width', (sw * TAIL[j].w).toFixed(3));
        sa(el, 'stroke-dasharray', seg.toFixed(2) + ' ' + (b.len * 3).toFixed(0));
        sa(el, 'stroke-dashoffset', (-(L - seg)).toFixed(2));
        sa(el, 'opacity', Math.min(1, TAIL[j].o * env).toFixed(3));
      });
    }
  }
  // ...and a soft flare at the hub, where the five tips meet as the outline completes
  let fl = 0;
  const B = beat(), tF = endOf(outInPh()), f0 = tF - 0.25 * B, fPk = tF + 0.06 * B;   // peaks just after the outline closes
  if (sOn && cfg.spark.flare > 0 && t > f0) fl = cfg.spark.flare * (t < fPk ? smooth((t - f0) / (fPk - f0)) : Math.exp(-(t - fPk) / (0.8 * B)));
  show(flare, fl > 0.003);
  if (fl > 0.003){
    sa(flare, 'opacity', Math.min(1, fl).toFixed(3));
    sa(flare, 'r', (20 + 16 * smooth(clamp((t - f0) / (2 * B), 0, 1))).toFixed(2));
  }

  // lettering
  if (centreStamp) setRevFade(t);
  const revDone = phase(t, revPhase()) >= 1;
  letters.forEach((l, i) => {
    if (centreStamp && l.word === 0){
      sa(l.g, 'mask', revDone ? 'none' : 'url(#liRevMask)'); sa(l.g, 'transform', 'translate(0 0)');
      sa(l.sharp, 'opacity', '1'); show(l.glow, false);
      return;
    }
    sa(l.g, 'mask', 'none');
    if (centreStamp){
      // Fuel: drops in from larger, faint while large; on impact it squashes a touch and springs back, with a flash
      const ts = stampStart(), tl = stampLand(), u = clamp((t - ts) / Math.max(1e-3, tl - ts), 0, 1), tau = t - tl, bp = bouncePeriod();
      let s = 1 + (cfg.stamp.scale - 1) * (1 - EASES.easeIn(u));
      if (tau > 0 && springOn() && !still) s = 1 - cfg.stamp.overshoot * Math.exp(-tau / (bp * 0.55)) * Math.sin(2 * Math.PI * tau / bp);
      const flash = tau < 0 || still ? 0 : Math.max(0, 1 - tau / beat()), go = easeOut(flash) * cfg.stamp.flash;   // the flash lasts one beat
      sa(l.sharp, 'opacity', smooth(clamp(u / 0.8, 0, 1)).toFixed(3));
      show(l.glow, go > 0.003); if (go > 0.003) sa(l.glow, 'opacity', go.toFixed(3));
      sa(l.g, 'transform', 'translate(' + FUEL_C.x + ' ' + FUEL_C.y + ') scale(' + s.toFixed(4) + ') translate(' + (-FUEL_C.x) + ' ' + (-FUEL_C.y) + ')');
      if (l === FUEL_FIRST) zoomBlur(still ? 1 : u, s);
      return;
    }
    // original: each letter pops in with a bloom
    const u = clamp((t - letterStart(i)) / Math.max(1e-3, sec(cfg.text.flash)), 0, 1);
    const body = easeOut(clamp(u / 0.3, 0, 1));
    const bloom = u <= 0 || still ? 0 : (u < 0.22 ? easeOut(u / 0.22) : 1 - easeInOut((u - 0.22) / 0.78));
    const s = 1 + cfg.text.pop * (1 - easeOut(clamp(u / 0.7, 0, 1)));
    const go = bloom * cfg.text.bloom;
    sa(l.sharp, 'opacity', body.toFixed(3));
    show(l.glow, go > 0.003); if (go > 0.003) sa(l.glow, 'opacity', go.toFixed(3));
    sa(l.g, 'transform', 'translate(' + l.cx + ' ' + l.cy + ') scale(' + s.toFixed(4) + ') translate(' + (-l.cx) + ' ' + (-l.cy) + ')');
  });
  if (!centreStamp) show(fuelGhostsG, false);

  // light pass: a slanted band crosses the finished logo once; inside it the logo is at full brightness with a
  // soft halo, while the rest dips slightly so the band reads as light moving across
  const gp = glintPhase(), pg = (t - gp.start) / gp.dur;
  const gOn = P && cfg.glint.on && !still && pg > 0 && pg < 1;
  show(glintM.host, gOn); show(glintW.host, gOn);
  const dimV = gOn ? (1 - cfg.glint.dim * Math.pow(Math.sin(Math.PI * pg), 2)).toFixed(4) : '1';
  sa(baseM, 'opacity', dimV); sa(baseW, 'opacity', dimV);
  if (gOn){
    const rad = cfg.glint.angle * Math.PI / 180;
    const reach = Math.abs(Math.cos(rad)) * 318 + Math.abs(Math.sin(rad)) * 86.5;   // half the lockup, measured across the band
    const w = cfg.glint.width, pad = 1.9 * w + 10;
    const x = LOCK_C.x - reach - pad + (2 * (reach + pad)) * easeInOut(pg);
    const rotW = 'rotate(' + cfg.glint.angle + ' ' + LOCK_C.x + ' ' + LOCK_C.y + ')';
    // the propeller layer is turned as a whole, so its band is turned back by the same angle to stay put on screen
    const rotM = 'rotate(' + (-ang).toFixed(3) + ' ' + HUB.x + ' ' + HUB.y + ') ' + rotW;
    for (const [G, rot] of [[glintM, rotM], [glintW, rotW]]){
      sa(G.grad, 'gradientTransform', rot); sa(G.wide, 'gradientTransform', rot);
      setBand(G.stops, x, w); setBand(G.wideStops, x, 1.9 * w);
      sa(G.haloUse, 'opacity', Math.min(1, cfg.glint.strength).toFixed(3));
      sa(G.haloFunc, 'slope', (1.8 * Math.max(1, cfg.glint.strength)).toFixed(3));
    }
  }

  // purple haze rising behind the logo
  let hz = 0;
  if (hazeOn()) hz = cfg.haze.strength * (still ? 1 : smooth(phase(t, hazePh())));
  if (hazeEl) ss(hazeEl, 'opacity', Math.min(1, hz).toFixed(3));
}

/* ==================== clock and spin ==================== */
// The logo's clock advances by the real time between frames, but never by more than MAX_DT at once: if the
// browser stalls, the animation waits for that moment instead of jumping ahead. It starts on the first frame
// the page actually draws, so an intro opened in a background tab still plays from the beginning.
const MAX_DT = 0.05;
let tNow = 0, lastNow = null, playing = true, speed = 1, lastDrawn = -1;
export const perf = { iv: [], rt: [] };

// Once the propeller is up to speed (keep-spinning mode), the spin is handed to the browser's animation engine,
// started at the time of the frame just drawn so the next frame carries straight on. Pausing, scrubbing or a
// change of settings takes it back, keeping the propeller exactly where it is on screen.
const wrap180 = a => ((a % 360) + 540) % 360 - 180;
const canHandOff = () => !still && playing && speed === 1 && cfg.afterIntro === 'spin' && tNow >= spinUpT() &&
                         typeof propEl.animate === 'function';
function handOff(frameTime){
  spinA0 = angleAt(tNow) + angleOffset;
  spinAnim = propEl.animate(
    [{ transform: 'rotate(' + spinA0.toFixed(3) + 'deg)' }, { transform: 'rotate(' + (spinA0 - 360).toFixed(3) + 'deg)' }],
    { duration: cfg.turn * 1000, iterations: Infinity, easing: 'linear' });
  if (frameTime != null) spinAnim.startTime = frameTime;
}
function takeBack(){
  if (!spinAnim) return;
  const onScreen = spinA0 - 360 * (Number(spinAnim.currentTime) || 0) / spinAnim.effect.getTiming().duration;
  spinAnim.cancel(); spinAnim = null;
  angleOffset = wrap180(onScreen - angleAt(tNow));
  smemo.delete(propEl);                    // the inline transform is current again
}

// advance the clock (call once per frame, with the frame's timestamp); returns the logo's time in seconds
export function tick(now){
  if (lastNow !== null && playing){
    const dt = Math.min(MAX_DT, Math.max(0, (now - lastNow) / 1000));
    tNow += dt * speed;
    perf.iv.push(now - lastNow);
    if (perf.iv.length > 900) perf.iv.shift();
  }
  lastNow = now;
  return tNow;
}
// draw the logo at the current time (skipped once the intro has finished and the spin is handed over)
export function draw(){
  if (spinAnim && tNow > totalDuration() && lastDrawn > totalDuration()) return;
  const r0 = performance.now();
  render(tNow);
  perf.rt.push(performance.now() - r0);
  if (perf.rt.length > 900) perf.rt.shift();
  lastDrawn = tNow;
  if (!spinAnim && canHandOff()) handOff(lastNow);
}
export const time = () => tNow;
export const isPlaying = () => playing;
export const steady = () => !!spinAnim;
export function play(){ if (playing) return; playing = true; lastNow = null; }
export function pause(){ manual(); takeBack(); playing = false; render(tNow); }
export function seek(t){ manual(); takeBack(); tNow = Math.max(0, t); lastDrawn = -1; render(tNow); }
// While the pre-made logo video plays (logo-video.js), the clock follows it and nothing is drawn here except the
// haze (a CSS layer); a manual control (the dev-site tuner) first hands back to the live logo.
let manualHook = null;
export function onManual(f){ manualHook = f; }
const manual = () => { if (manualHook) manualHook(); };
export function follow(t){ tNow = t; lastNow = null; return tNow; }
export function hazeAt(t){
  const hz = hazeOn() ? cfg.haze.strength * (still ? 1 : smooth(phase(t, hazePh()))) : 0;
  if (hazeEl) ss(hazeEl, 'opacity', Math.min(1, hz).toFixed(3));
}
export function replay(){ manual(); takeBack(); angleOffset = 0; perf.iv.length = 0; perf.rt.length = 0; tNow = 0; lastDrawn = -1; playing = true; lastNow = null; render(0); }
export function setSpeed(s){ takeBack(); speed = s; }
// after a change of settings: redraw now, and let the spin be handed over again with the new speed
export function refresh(){ takeBack(); lastDrawn = -1; render(tNow); }
export { buildBlades as rebuild };
// reduced motion, or no opening: the finished logo, upright and sharp
export function finish(){ takeBack(); still = true; playing = false; tNow = totalDuration(); render(tNow); }

// when the logo is fully built, and when every effect has finished
export const introEnd = logoComplete;
export const animEnd = () => totalDuration() - 0.4;
// the tempo, for the globe (home-intro.js): seconds per beat and per bar, and the globe's cues in seconds
export { beat, sec };
export const globePlan = () => ({ load: sec(cfg.globe.load), at: sec(cfg.globe.at), fade: sec(cfg.globe.fade), bar: cfg.turn });
// The propeller's own clock, in seconds: it is exactly in its logo position whenever this is a whole number
// of turns. Read from the angle actually on screen, so it stays true once the graphics card has the spin.
export function poseClock(){
  let ang;
  if (spinAnim) ang = spinA0 - 360 * (Number(spinAnim.currentTime) || 0) / (cfg.turn * 1000);
  else ang = still ? 0 : angleAt(tNow) + (cfg.afterIntro === 'spin' ? angleOffset : 0);
  return -ang / spinW();
}
export { totalDuration, LITE };
export const profile = () => ({ lite: LITE, ghosts: ghosts.length, linePx: Math.max(cfg.minLinePx, cfg.strokeWidth * ppu) });

render(0);
