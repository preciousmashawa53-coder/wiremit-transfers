-- Sample data (fake people, for testing only)

INSERT INTO customers (full_name, email) VALUES
    ('Tendai Moyo',  'tendai@example.com'),
    ('Chipo Ndlovu', 'chipo@example.com'),
    ('Kuda Banda',   'kuda@example.com'),
    ('Nyasha Dube',  'nyasha@example.com');   -- never sends: for query (c)

INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Rudo Moyo',      '+263771000001'),
    (1, 'Farai Moyo',     '+263771000002'),
    (2, 'Tatenda Ndlovu', '+263771000003'),
    (3, 'Grace Banda',    '+263771000004');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1,  100.00,  3.00,  103.00, 'PAID',      now() - interval '20 days'),
    (1, 2,   50.00,  2.00,   52.00, 'PENDING',   now() - interval '3 hours'),
    (1, 1,  250.00,  7.50,  257.50, 'PAID',      now() - interval '2 days'),
    (2, 3,   10.00,  2.00,   12.00, 'FAILED',    now() - interval '5 days'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',      now() - interval '1 day'),
    (2, 3,   75.00,  2.25,   77.25, 'PENDING',   now() - interval '10 minutes'),
    (3, 4,  500.00, 15.00,  515.00, 'CANCELLED', now() - interval '4 days'),
    (3, 4,   66.67,  2.00,   68.67, 'PENDING',   now() - interval '2 hours'),
    (1, 2,  200.00,  6.00,  206.00, 'PAID',      now() - interval '40 days'),
    (3, 4,   30.00,  2.00,   32.00, 'PAID',      now() - interval '6 hours');