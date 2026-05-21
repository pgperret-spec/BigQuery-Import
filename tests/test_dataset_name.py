from app.utils import dataset_name_from_filename


def test_dataset_name_cleanup():
    assert dataset_name_from_filename("student_20240501.csv") == "student"
    assert dataset_name_from_filename("payment_file_001_.txt") == "payment_file"
