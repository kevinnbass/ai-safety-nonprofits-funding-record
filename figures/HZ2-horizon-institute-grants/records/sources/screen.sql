-- Initial search of an index of IRS grant entries. The table name here is generic.
-- The offline reader starts with the saved result in screen.tsv.
SELECT * FROM irs_990_grants
WHERE recipient_ein='874657441'
OR (upper(recipient_name COLLATE "C") LIKE '%HORIZ%' AND 
 (recipient_state='DC' OR recipient_zip LIKE '20009%' OR recipient_zip LIKE '20036%'
  OR upper(recipient_name COLLATE "C") SIMILAR TO '%(INST|PUBL|SERV|POLIC|GOVERN|FELL|HIPS|SERVICE)%'))
OR upper(recipient_name COLLATE "C") LIKE '%INST%PUB%SERV%' AND (recipient_state='DC' OR recipient_zip LIKE '20009%' OR recipient_zip LIKE '20036%')
OR upper(grant_purpose COLLATE "C") LIKE '%HORIZ%IN%PUB%'
ORDER BY tax_year,ein,object_id,recipient_name;
