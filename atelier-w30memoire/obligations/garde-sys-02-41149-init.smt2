; OBLIGATION garde-sys-02-41149-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242880))
(assert
 (let (($x116 (and (>= (+ base_init 0) 5242880) (<= (+ (+ base_init 0) 4096) 5246976))))
(not $x116)))
(check-sat)
