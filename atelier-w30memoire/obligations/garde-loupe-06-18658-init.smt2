; OBLIGATION garde-loupe-06-18658-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 57336))
(assert
 (let (($x17 (and (>= (+ base_init 8) 57344) (<= (+ (+ base_init 8) 960) 58304))))
(not $x17)))
(check-sat)
