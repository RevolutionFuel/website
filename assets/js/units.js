// Shared fuel units and conversions, used by the fuel tools.
//
// Volume correction uses the ASTM D1250-80 / API MPMS 11.1 Table 54B
// (generalised products) formulas. Results are approximate: commercial
// quantities are settled on the tables named in the supply contract.

export const WATER_60F = 999.016; // kg/m³, density of water at 60 °F, for SG ↔ density

export const VOLUME_UNITS = {           // litres per unit
  L:   { label: 'Litres', word: 'litres', litres: 1 },
  m3:  { label: 'Cubic metres (m³)', word: 'm³', litres: 1000 },
  usg: { label: 'US gallons', word: 'US gallons', litres: 3.785411784 },
  ig:  { label: 'Imperial gallons', word: 'imperial gallons', litres: 4.54609 },
  bbl: { label: 'Barrels (US, 42 USG)', word: 'barrels', litres: 158.987294928 },
};
export const MASS_UNITS = {             // kilograms per unit
  mt: { label: 'Metric tonnes', word: 'metric tonnes', kg: 1000 },
  kg: { label: 'Kilograms', word: 'kg', kg: 1 },
  lt: { label: 'Long tons', word: 'long tons', kg: 1016.0469088 },
  st: { label: 'Short tons', word: 'short tons', kg: 907.18474 },
};

// Table 54B thermal expansion coefficient at 15 °C for a density in kg/m³.
function alpha15(rho) {
  if (rho < 770.5) return 346.4228 / rho ** 2 + 0.4388 / rho;     // gasolines
  if (rho < 787.5) return -0.00336312 + 2680.3206 / rho ** 2;     // transition zone
  if (rho < 839.0) return 594.5418 / rho ** 2;                    // jet fuels, kerosenes
  return 186.9696 / rho ** 2 + 0.4862 / rho;                      // fuel oils, diesel, gasoil
}

// Volume correction factor: converts a volume at t °C to its volume at 15 °C.
export function vcf(rho15, tC) {
  const a = alpha15(rho15);
  const dt = tC - 15;
  return Math.exp(-a * dt * (1 + 0.8 * a * dt));
}

export const apiFromDensity = rho => 141.5 / (rho / WATER_60F) - 131.5;
export const densityFromApi = api => (141.5 / (api + 131.5)) * WATER_60F;

