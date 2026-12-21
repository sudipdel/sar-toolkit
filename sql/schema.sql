DROP TABLE IF EXISTS runs;
CREATE TABLE runs (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    step              TEXT    NOT NULL,
    band              TEXT    NOT NULL,
    platform          TEXT    NOT NULL,
    canopy_loss_db    REAL    NOT NULL,
    nav_error_lam     REAL    NOT NULL,
    snr_db            REAL    NOT NULL,
    gr_fwhm_m         REAL,
    az_fwhm_m         REAL,
    pos_err_m         REAL,
    peak_db           REAL,
    detected          INTEGER NOT NULL,
    seed              INTEGER NOT NULL,
    receiver_version  TEXT    NOT NULL,
    circuit_settings  TEXT    NOT NULL,
    created_at        TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_runs_band ON runs(band);
CREATE INDEX IF NOT EXISTS idx_runs_step ON runs(step);
CREATE INDEX IF NOT EXISTS idx_runs_rx   ON runs(receiver_version);
