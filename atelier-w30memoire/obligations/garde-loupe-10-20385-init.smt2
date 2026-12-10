; OBLIGATION garde-loupe-10-20385-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 57343))
(assert
 (let (($x126 (and (>= (+ base_init 1) 57344) (<= (+ (+ base_init 1) 960) 58304))))
(not $x126)))
(check-sat)
