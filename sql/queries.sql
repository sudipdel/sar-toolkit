-- Query 1: Detection rate and mean peak/SCR by band (Step 5 foliage runs)
SELECT
    band,
    COUNT(*)                                  AS trials,
    ROUND(100.0 * AVG(detected), 1)           AS det_rate_pct,
    ROUND(AVG(canopy_loss_db), 1)             AS assumed_loss_db,
    ROUND(AVG(peak_db), 2)                    AS mean_scr_db
FROM runs
WHERE step = 'step05_foliage'
GROUP BY band
ORDER BY det_rate_pct DESC, band;

-- Query 2: Resolution by band and platform (Drone vs. Truck)
SELECT
    platform,
    band,
    ROUND(AVG(gr_fwhm_m), 3)                  AS gr_fwhm_m,
    ROUND(AVG(az_fwhm_m), 3)                  AS az_fwhm_m,
    ROUND(AVG(pos_err_m), 3)                  AS mean_pos_err_m
FROM runs
WHERE gr_fwhm_m IS NOT NULL AND az_fwhm_m IS NOT NULL
GROUP BY platform, band
ORDER BY platform, band;

-- Query 3: Peak loss against navigation error (Step 6 sweep)
SELECT
    nav_error_lam,
    COUNT(*)                                  AS trials,
    ROUND(AVG(peak_db), 2)                    AS mean_peak_db,
    ROUND(MIN(peak_db), 2)                    AS min_peak_db,
    ROUND(MAX(peak_db), 2)                    AS max_peak_db
FROM runs
WHERE step = 'step06_nav_error'
GROUP BY nav_error_lam
ORDER BY nav_error_lam;

-- Query 4: Receiver version summary (ready for Version B / Step 12 comparison)
SELECT
    receiver_version,
    COUNT(*)                                  AS total_runs,
    ROUND(100.0 * AVG(detected), 1)           AS overall_det_pct,
    ROUND(AVG(peak_db), 2)                    AS mean_metric_db
FROM runs
GROUP BY receiver_version;
