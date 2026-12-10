; OBLIGATION garde-tls13-20-60098-safe — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base () Int)
(declare-fun addr () Int)
(assert
 (and (>= (+ base 1) 5242880) (<= (+ (+ base 1) 4096) 5246976)))
(assert
 (let ((?x70 (+ base 1)))
 (= addr ?x70)))
(assert
 (let (($x83 (>= addr 5246976)))
(or (< addr 5242880) $x83)))
(check-sat)
