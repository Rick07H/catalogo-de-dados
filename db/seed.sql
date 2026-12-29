-- Dataset de exemplo (dados fictícios, criados para estudo)
INSERT INTO dataset (id, name, description, file_format, source, row_count)
VALUES (1, 'Vendas de mercado', 'Itens vendidos em um mercado em novembro de 2026',
        'CSV', 'Dados fictícios, criados para estudo', 203);

INSERT INTO dataset_column (dataset_id, name, data_type, nullable)
VALUES (1, 'produto',         'texto',   false),
       (1, 'forma_pagamento', 'texto',   true),
       (1, 'quantidade',      'inteiro', false);
