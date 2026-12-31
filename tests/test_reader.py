import io
import ipaddress

import pytest

from members_reader import REQUIRED_COLUMNS, Member, MembersFormatError, load_members, read_members

HEADER = ";".join(REQUIRED_COLUMNS)


def test_loads_example_file(example_file):
    members = load_members(example_file)

    assert len(members) == 5
    assert members[0] == Member(
        1, "Ada", "Martin", "ada.martin@example.com", "Female", "192.0.2.10"
    )
    assert members[0].full_name == "Ada Martin"


def test_accepts_str_path(example_file):
    assert len(load_members(str(example_file))) == 5


def test_accepts_open_stream():
    stream = io.StringIO(f"{HEADER}\n7;Zoé;Roux;z@example.com;Female;192.0.2.1\n")
    [member] = load_members(stream)
    assert member.id == 7
    assert member.full_name == "Zoé Roux"


def test_read_members_is_lazy():
    stream = io.StringIO(f"{HEADER}\n1;A;B;a@b.c;F;1.1.1.1\nnot-an-id;A;B;a@b.c;F;1.1.1.1\n")
    iterator = read_members(stream)
    assert next(iterator).id == 1
    with pytest.raises(MembersFormatError):
        next(iterator)


def test_strips_whitespace_and_skips_blank_lines(write_csv):
    path = write_csv(f"{HEADER}\n\n 1 ; Ada ; Martin ;a@b.c;F; 192.0.2.1 \n\n")
    [member] = load_members(path)
    assert member == Member(1, "Ada", "Martin", "a@b.c", "F", "192.0.2.1")


def test_reads_utf8_with_bom(write_csv):
    path = write_csv(f"{HEADER}\n1;Chloé;Dubois;c@d.e;F;192.0.2.1\n", encoding="utf-8-sig")
    [member] = load_members(path)
    assert member.first_name == "Chloé"


def test_custom_delimiter(write_csv):
    path = write_csv(",".join(REQUIRED_COLUMNS) + "\n1,Ada,Martin,a@b.c,F,192.0.2.1\n")
    assert load_members(path, delimiter=",")[0].last_name == "Martin"


def test_extra_and_reordered_columns_are_accepted(write_csv):
    path = write_csv(
        "ip_address;email;phone;last_name;first_name;id;gender\n"
        "192.0.2.1;a@b.c;555;Martin;Ada;1;F\n"
    )
    assert load_members(path)[0] == Member(1, "Ada", "Martin", "a@b.c", "F", "192.0.2.1")


def test_empty_file_raises(write_csv):
    with pytest.raises(MembersFormatError, match="empty") as info:
        load_members(write_csv(""))
    assert info.value.line is None


def test_missing_column_raises(write_csv):
    path = write_csv("id;first_name;last_name;email;gender\n1;A;B;a@b.c;F\n")
    with pytest.raises(MembersFormatError, match=r"missing column.*ip_address") as info:
        load_members(path)
    assert info.value.line == 1


def test_wrong_delimiter_gives_hint(example_file):
    with pytest.raises(MembersFormatError, match="delimiter"):
        load_members(example_file, delimiter=",")


def test_short_row_raises_with_line_number(write_csv):
    path = write_csv(f"{HEADER}\n1;A;B;a@b.c;F;1.1.1.1\n2;A;B\n")
    with pytest.raises(MembersFormatError, match="too few fields") as info:
        load_members(path)
    assert info.value.line == 3


def test_non_integer_id_raises(write_csv):
    path = write_csv(f"{HEADER}\nabc;A;B;a@b.c;F;1.1.1.1\n")
    with pytest.raises(MembersFormatError, match="'abc' is not an integer") as info:
        load_members(path)
    assert info.value.line == 2


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_members(tmp_path / "nope.csv")


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [("Ada", "Martin", "Ada Martin"), ("Ada", "", "Ada"), ("", "Martin", "Martin"), ("", "", "")],
)
def test_full_name(first, last, expected):
    assert Member(1, first, last, "", "", "").full_name == expected


def test_ip_property():
    assert Member(1, "", "", "", "", "192.0.2.1").ip == ipaddress.IPv4Address("192.0.2.1")
    assert Member(1, "", "", "", "", "2001:db8::1").ip.version == 6
    assert Member(1, "", "", "", "", "not an ip").ip is None
    assert Member(1, "", "", "", "", "").ip is None


def test_member_is_immutable_and_hashable():
    member = Member(1, "A", "B", "", "", "")
    with pytest.raises(AttributeError):
        member.first_name = "X"  # type: ignore[misc]
    assert {member: True}[Member(1, "A", "B", "", "", "")]


def test_to_dict_uses_column_order():
    member = Member(1, "A", "B", "a@b.c", "F", "1.1.1.1")
    assert tuple(member.to_dict()) == REQUIRED_COLUMNS
