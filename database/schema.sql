CREATE TABLE units (
    experiment_id VARCHAR NOT NULL,
    unit_id BIGINT NOT NULL CHECK (unit_id > 0),
    source VARCHAR NOT NULL,
    source_version VARCHAR NOT NULL,
    assignment VARCHAR NOT NULL CHECK (assignment IN ('No E-Mail', 'Mens E-Mail', 'Womens E-Mail')),
    exposure BOOLEAN,
    recency UTINYINT NOT NULL CHECK (recency BETWEEN 1 AND 12),
    history_segment VARCHAR NOT NULL,
    history DECIMAL(14,2) NOT NULL CHECK (history >= 0),
    mens BOOLEAN NOT NULL,
    womens BOOLEAN NOT NULL,
    zip_code VARCHAR NOT NULL,
    newbie BOOLEAN NOT NULL,
    channel VARCHAR NOT NULL,
    visit BOOLEAN NOT NULL,
    conversion BOOLEAN NOT NULL,
    spend DECIMAL(14,2) NOT NULL CHECK (spend >= 0),
    PRIMARY KEY (experiment_id, unit_id)
);

CREATE VIEW baseline AS
SELECT experiment_id, unit_id, recency, history_segment, history,
       mens, womens, zip_code, newbie, channel
FROM units;
