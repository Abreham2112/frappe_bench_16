app_name = "anbesa_hr"
app_title = "anbesa_hr"
app_publisher = "Abreham"
app_description = "no"
app_email = "abshe2121@gmail.com"
app_license = "mit"
fixtures = [
     {
        "dt": "Custom Field",
        "filters": [
            ["dt", "in", ["Designation"]]
        ]
    },
    {
        "dt": "Property Setter",
        "filters": [
            ["doc_type", "in", ["Designation"]]
        ]
    },
    {
        "dt": "Custom DocPerm",
        "filters": [
            ["parent", "in", ["Designation"]]
        ]
    },
    {
        "dt": "Client Script",
        "filters": [
          
            ["dt", "in", ["Designation"]]
        ]
    }
]
