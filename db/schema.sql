-- Um dataset por linha
CREATE TABLE dataset (
    id          int PRIMARY KEY,
    name        varchar(100) NOT NULL,
    description text         NOT NULL,
    file_format varchar(10)  NOT NULL,
    source      varchar(100) NOT NULL,
    row_count   int          NOT NULL
);

-- Uma linha por coluna de cada dataset
CREATE TABLE dataset_column (
    id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dataset_id  int          NOT NULL REFERENCES dataset(id),
    name        varchar(100) NOT NULL,
    data_type   varchar(50)  NOT NULL,
    nullable    boolean      NOT NULL
);
