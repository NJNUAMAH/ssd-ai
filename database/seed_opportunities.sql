-- Starter seed data for SSD AI Knowledge Base (UESD School of Sustainable Development)

insert into public.opportunities (
    title,
    organization,
    category,
    target_programmes,
    study_level,
    destination,
    funding_type,
    deadline_note,
    apply_url,
    summary
)
values
    (
        'Erasmus Mundus Joint Master Degrees (EMJMD)',
        'European Commission',
        'scholarship',
        array['Environmental Management', 'Sustainable Development', 'Water Resources Development', 'Energy Sustainability', 'Sustainable Agriculture'],
        'Master''s',
        'Europe',
        'Fully Funded',
        'Check official programme call dates annually; verify on official portals.',
        'https://www.erasmus-mundus.study/',
        'Joint international master''s programmes across European universities covering sustainability, environmental policy, climate, and resource management.'
    ),
    (
        'Commonwealth Shared Scholarships',
        'Commonwealth Scholarship Commission (UK)',
        'scholarship',
        array['Environmental Management', 'Sustainable Development', 'Water Resources Development', 'Energy Sustainability', 'Sustainable Agriculture'],
        'Master''s',
        'United Kingdom',
        'Fully Funded',
        'Check annual application window on official CSC portal.',
        'https://cscuk.fcdo.gov.uk/scholarships/',
        'Supports master''s study at participating UK universities for citizens of developing Commonwealth countries including Ghana.'
    ),
    (
        'DAAD EPOS Development-Related Postgraduate Courses',
        'DAAD (Germany)',
        'scholarship',
        array['Environmental Management', 'Sustainable Development', 'Water Resources Development', 'Energy Sustainability', 'Sustainable Agriculture'],
        'Master''s / PhD',
        'Germany',
        'Fully Funded',
        'Check specific course deadlines on DAAD portal.',
        'https://www2.daad.de/deutschland/stipendium/datenbank/en/21148-scholarship-database/',
        'Postgraduate courses at German universities focused on sustainable development, environment, water, energy, and agriculture for graduates with relevant work/project experience.'
    ),
    (
        'IHE Delft Fellowships & Postgraduate Programmes',
        'IHE Delft Institute for Water Education',
        'graduate_programme',
        array['Water Resources Development', 'Environmental Management', 'Sustainable Development'],
        'Master''s',
        'Netherlands',
        'Varies / Fellowship Dependent',
        'Check programme admissions and fellowship windows on IHE Delft website.',
        'https://www.un-ihe.org/',
        'Specialized water and environmental education and research programmes relevant to water resources management and climate resilience.'
    ),
    (
        'UESD SSD Opportunity Hub Listings',
        'School of Sustainable Development, UESD',
        'event',
        array['Environmental Management', 'Sustainable Development', 'Water Resources Development', 'Energy Sustainability', 'Sustainable Agriculture'],
        'Undergraduate / Graduate',
        'Ghana & International',
        'Various',
        'Updated on the SSD Opportunity Hub; always verify official deadlines.',
        'https://sites.google.com/jm.uesd.edu.gh/ssdopportunityhub/home',
        'Curated hub for UESD SSD students and alumni featuring scholarships, fellowships, internships, calls, and opportunity updates.'
    );
