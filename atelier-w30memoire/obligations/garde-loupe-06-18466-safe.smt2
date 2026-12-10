; OBLIGATION garde-loupe-06-18466-safe — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base () Int)
(declare-fun addr () Int)
(assert
 (and (>= (+ base 4) 57344) (<= (+ (+ base 4) 960) 58304)))
(assert
 (let ((?x110 (+ base 4)))
 (= addr ?x110)))
(assert
 (let (($x70 (>= addr 58304)))
(or (< addr 57344) $x70)))
(check-sat)
