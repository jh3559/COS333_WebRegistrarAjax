import contextlib
import sqlite3

_DATABASE_URL = 'file:reg.sqlite?mode=ro'

def esc(s):
    r = s.replace("\\", "\\\\").replace("_", r"\_").replace("%", r"\%")
    return r

def build_search(search):
    return f" AND LOWER({search}) LIKE ? ESCAPE '\\'"

def get_overviews(dept, num, area, title):
    with sqlite3.connect(_DATABASE_URL, isolation_level=None,
        uri=True) as connection:

        with contextlib.closing(connection.cursor()) as cur:
            sql_code = (
                "SELECT classes.classid, crosslistings.dept, "
                "crosslistings.coursenum, courses.area, "
                "courses.title FROM classes, courses, "
                "crosslistings WHERE "
                "classes.courseid = courses.courseid "
                "AND courses.courseid = crosslistings.courseid "
            )
            all_args = []

            if dept:
                sql_code += build_search("crosslistings.dept")
                all_args.append(f"%{esc(dept)}%")

            if num:
                sql_code += build_search("crosslistings.coursenum")
                all_args.append(f"%{esc(num)}%")

            if area:
                sql_code += build_search("courses.area")
                all_args.append(f"%{esc(area)}%")

            if title:
                sql_code += build_search("courses.title")
                all_args.append(f"%{esc(title)}%")

            sql_code += (" ORDER by crosslistings.dept ASC, "
                "crosslistings.coursenum ASC, classes.classid ASC")
            cur.execute(sql_code, all_args)
            overviews = []
            for row in cur.fetchall():
                overviews.append({'classid': row[0],
                            'dept': row[1],
                            'coursenum': row[2],
                            'area': row[3],
                            'title': row[4]})
    return overviews

def get_details(clsid):
    with sqlite3.connect(_DATABASE_URL, isolation_level=None,
        uri=True) as connection:

        with contextlib.closing(connection.cursor()) as cursor:
            # load data from classes
            cursor.execute("SELECT courseid, days, starttime, endtime, \
                        bldg, roomnum FROM classes WHERE classid = ?",
                        [clsid])

            classesr = cursor.fetchone()

            if classesr is None:
                raise ValueError
            courseid = classesr[0]

            # load dep and num from crosslistings
            cursor.execute('''SELECT dept, coursenum FROM crosslistings
                    WHERE courseid = ? ORDER by crosslistings.dept ASC,
                    crosslistings.coursenum ASC''', [courseid])

            deptcoursenums = []
            for row in cursor.fetchall(): # pack the list appropriately
                deptcoursenums.append({"dept": row[0],
                                       "coursenum":row[1]})

            # load data from courses
            cursor.execute("SELECT area, title, descrip, prereqs FROM "\
                "courses WHERE courseid = ?", [courseid])
            coursesr = cursor.fetchone()

            # load profid from coursesprofs
            cursor.execute("SELECT profid FROM coursesprofs WHERE " \
                "courseid = ?", [courseid])
            profnames = []
            for (profid, ) in cursor.fetchall():
                # then extract profnames from profs using the id's
                cursor.execute("SELECT * FROM profs WHERE profid = ?",
                    [profid])
                profnames.append(cursor.fetchone()[1])
            profnames.sort()

            details = {'classid': clsid,
                    'days': classesr[1],
                    'starttime': classesr[2],
                    'endtime': classesr[3],
                    'bldg': classesr[4],
                    'roomnum': str(classesr[5]),
                    'courseid': courseid,
                    'deptcoursenums': deptcoursenums,
                    'area': coursesr[0],
                    'title': coursesr[1],
                    'descrip': coursesr[2],
                    'prereqs': coursesr[3],
                    'profnames': profnames
                }
    return details
