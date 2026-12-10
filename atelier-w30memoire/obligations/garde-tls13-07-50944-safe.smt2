; OBLIGATION garde-tls13-07-50944-safe — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base () Int)
(declare-fun addr () Int)
(assert
 (and (>= (+ base 8) 5242880) (<= (+ (+ base 8) 4096) 5246976)))
(assert
 (let ((?x75 (+ base 8)))
 (= addr ?x75)))
(assert
 (let (($x83 (>= addr 5246976)))
(or (< addr 5242880) $x83)))
(check-sat)
