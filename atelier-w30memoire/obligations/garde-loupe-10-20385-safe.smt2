; OBLIGATION garde-loupe-10-20385-safe — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base () Int)
(declare-fun addr () Int)
(assert
 (and (>= (+ base 1) 57344) (<= (+ (+ base 1) 960) 58304)))
(assert
 (let ((?x95 (+ base 1)))
 (= addr ?x95)))
(assert
 (let (($x70 (>= addr 58304)))
(or (< addr 57344) $x70)))
(check-sat)
