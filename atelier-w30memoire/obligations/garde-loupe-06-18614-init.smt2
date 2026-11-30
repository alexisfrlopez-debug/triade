; OBLIGATION garde-loupe-06-18614-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 57344))
(assert
 (let (($x125 (and (>= (+ base_init 0) 57344) (<= (+ (+ base_init 0) 960) 58304))))
(not $x125)))
(check-sat)
