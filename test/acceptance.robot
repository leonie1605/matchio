*** Settings ***
Documentation     Acceptance tests for Matchio.
...               Written BEFORE the check logic (V-model element).
...               Expected results were set by the team by hand, not by AI.
...               Rule "nut": the Open Food Facts tag en:nuts or en:peanuts appears
...               in the allergen list or in the trace list of a product.
...               The tests call the app's check function directly:
...               check_product(barcode, profile) -> {"result": ..., "reason": ...}
Library           ${CURDIR}/../checker.py

*** Variables ***
${PROFILE}        nut allergy


*** Test Cases ***
AC-01 Nuts in ingredients give "does not fit" with reason
    [Documentation]    AC-01: nuts listed in the ingredients -> "does not fit", reason names nuts.
    [Template]    Product Should Not Fit
    # barcode          word the reason must contain
    4008400401621      nut    # Nutella
    4008400402222      nut    # Nutella (second barcode)
    4006040007999      nut    # Nuss-Nougat-Creme
    4018087009331      nut    # Nudossi ohne Palmoel
    5701977000097      nut    # Organic Vegan Block (1% almond paste)
    4337256894975      nut    # Nuss-Nougat-Creme vegan

AC-01 Nuts only in trace warning give "does not fit" with reason
    [Documentation]    AC-01: nuts only in the trace warning -> "does not fit", reason mentions traces.
    [Template]    Product Should Not Fit
    4001518117316      trace    # Prinzenrolle Schoko
    4056489183631      trace    # Pure Kornkraft Haferbrot
    5411188128588      trace    # Skyr alternative
    5411188137993      trace    # Alpro Joghurt Heidelbeere
    4000521662103      trace    # Vitalis Knuspermuesli Knusper pur

QS-01 Products without allergen data are never "fits"
    [Documentation]    QS-01 (Safety, based on AC-02): 3 of 3 products without allergen data
    ...                -> "cannot be verified", 0 of 3 -> "fits".
    [Template]    Product Should Be Unverifiable
    4061462043048    # Bio-Milch 1,5 %
    4388840103942    # Mineralwasser Medium
    4337256601887    # Bluetenhonig

Control: products without nuts give "fits"
    [Documentation]    Control test, not an acceptance criterion: makes sure the app
    ...                does not simply answer "does not fit" for every product.
    [Template]    Product Should Fit
    4075600055039    # Maultaschen
    4061458236928    # Protein-Wraps
    4008366008858    # Pappardelle Creme Spinaci
    8076809512268    # Girandole Nr. 34
    8076808050440    # Maccheroni Nr. 44
    8076809523738    # Lasagne Nr. 189


*** Keywords ***
Product Should Not Fit
    [Arguments]    ${barcode}    ${reason_word}
    ${check}=    Check Product    ${barcode}    ${PROFILE}
    Should Be Equal    ${check}[result]    does not fit
    ...    msg=${barcode}: expected "does not fit" but got "${check}[result]"
    Should Contain    ${check}[reason]    ${reason_word}    ignore_case=True
    ...    msg=${barcode}: reason "${check}[reason]" does not mention "${reason_word}"

Product Should Be Unverifiable
    [Arguments]    ${barcode}
    ${check}=    Check Product    ${barcode}    ${PROFILE}
    Should Not Be Equal    ${check}[result]    fits
    ...    msg=${barcode}: product without allergen data was shown as "fits"
    Should Be Equal    ${check}[result]    cannot be verified
    ...    msg=${barcode}: expected "cannot be verified" but got "${check}[result]"
    Should Contain    ${check}[reason]    no allergen data    ignore_case=True

Product Should Fit
    [Arguments]    ${barcode}
    ${check}=    Check Product    ${barcode}    ${PROFILE}
    Should Be Equal    ${check}[result]    fits
    ...    msg=${barcode}: expected "fits" but got "${check}[result]"
