; OBLIGATION garde-tls13-07-50944-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 5242872))
(assert
 (let (($x51 (and (>= (+ base_init 8) 5242880) (<= (+ (+ base_init 8) 4096) 5246976))))
(not $x51)))
(check-sat)
