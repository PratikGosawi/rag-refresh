"""A made-up handbook for a made-up company, before and after one day of edits.

Every policy holds one number we can check. Kinds of change:
  edited     the number changes, the document keeps its shape
  shortened  five sections become two, and the number moves from the last section to the second
  deleted    the policy is withdrawn
  unchanged  control group
"""
from dataclasses import dataclass

COMPANY = "Northfold"


@dataclass(frozen=True)
class Policy:
    kind: str
    title: str
    rule: str        # {n} is the number we check
    old: int
    new: int | None  # None when the policy is withdrawn
    ask: tuple[str, str]

    @property
    def id(self):
        return self.title.lower().replace(" ", "-")


def P(kind, title, rule, old, new, a, b):
    return Policy(kind, title, rule, old, new, (a, b))


POLICIES = [
    # edited
    P("edited", "Customer refunds", "Customers can ask for a refund within {n} days of delivery.", 30, 14, "How many days do customers have to ask for a refund?", "A customer wants their money back. What is the time limit in days?"),
    P("edited", "Hotel bookings", "Hotel rooms may cost up to {n} euros a night.", 180, 145, "What is the most I can spend on a hotel room per night?", "I'm booking a hotel for a work trip. What's the nightly limit in euros?"),
    P("edited", "Password length", "Passwords must be at least {n} characters long.", 12, 16, "How long does my password have to be?", "What is the minimum number of characters for a password?"),
    P("edited", "Parental leave", "New parents receive {n} weeks of paid leave.", 20, 26, "How many weeks of paid parental leave do we get?", "I'm having a baby. How many paid weeks off will I receive?"),
    P("edited", "Expense claims", "Expense claims must be filed within {n} days of the purchase.", 60, 45, "How many days do I have to file an expense claim?", "I bought something for work. How soon, in days, must I claim it back?"),
    P("edited", "Meeting rooms", "A meeting room can be booked for up to {n} hours at a time.", 4, 2, "For how many hours can I book a meeting room?", "What is the longest meeting room booking allowed, in hours?"),
    P("edited", "Training budget", "Each employee has a training budget of {n} euros a year.", 1200, 1500, "How big is my yearly training budget?", "How many euros can I spend on courses each year?"),
    P("edited", "Laptop replacement", "Laptops are replaced every {n} months.", 36, 48, "How often are laptops replaced, in months?", "After how many months can I get a new laptop?"),
    P("edited", "Support response", "Urgent support tickets get a first reply within {n} minutes.", 60, 25, "How fast do we reply to urgent support tickets?", "What is the first reply target for an urgent ticket, in minutes?"),
    P("edited", "Notice period", "Employees must give {n} days of notice before leaving.", 28, 56, "How many days of notice do I have to give when I resign?", "I'm leaving the company. How long is the notice period in days?"),
    # shortened
    P("shortened", "Annual leave carry over", "Employees can carry over {n} unused leave days into the next year.", 8, 3, "How many unused leave days can I carry over to next year?", "I still have holiday left in December. How many days can I keep?"),
    P("shortened", "Remote work abroad", "Employees can work from another country for up to {n} days a year.", 40, 21, "How many days a year can I work from another country?", "I'd like to work from abroad for a while. What's the yearly limit in days?"),
    P("shortened", "Gift acceptance", "Gifts from suppliers may be worth up to {n} euros.", 75, 35, "What is the maximum value of a supplier gift I can accept?", "A supplier sent me a present. Up to how many euros is allowed?"),
    P("shortened", "Office visitors", "A host can bring at most {n} visitors at once.", 9, 5, "How many visitors can I bring to the office at once?", "What is the visitor limit per host?"),
    P("shortened", "Mileage rate", "Driving your own car for work is paid at {n} cents per kilometre.", 42, 31, "How many cents per kilometre do I get for using my own car?", "What is the mileage rate in cents?"),
    P("shortened", "Backup retention", "Database backups are kept for {n} days.", 90, 35, "For how many days do we keep database backups?", "How old can a database backup be before it's removed, in days?"),
    P("shortened", "Interview panel", "A candidate meets at most {n} interviewers.", 7, 4, "What is the maximum number of interviewers per candidate?", "How many interviewers can one candidate meet?"),
    P("shortened", "Late delivery credit", "Customers get a credit of {n} percent when a delivery is late.", 15, 10, "What credit do customers get for a late delivery, in percent?", "A parcel arrived late. What percentage credit do we offer?"),
    P("shortened", "Overtime approval", "Overtime above {n} hours a month needs a director's approval.", 20, 12, "Above how many overtime hours a month do I need a director's approval?", "At what number of monthly overtime hours does a director have to approve?"),
    P("shortened", "Contractor access", "Contractor accounts expire after {n} days.", 120, 80, "After how many days do contractor accounts expire?", "How long does a contractor's account last, in days?"),
    # deleted
    P("deleted", "Birthday vouchers", "Every employee receives a birthday voucher worth {n} euros.", 50, None, "How much is the birthday voucher worth?", "What voucher do I get on my birthday, in euros?"),
    P("deleted", "Referral bonus", "Referring a new colleague earns a bonus of {n} euros.", 1000, None, "How much is the bonus for referring a new colleague?", "My friend was hired after I recommended them. How many euros do I get?"),
    P("deleted", "Summer hours", "In July and August the working day ends {n} hours early on Fridays.", 3, None, "How many hours early can I leave on Fridays in summer?", "What are the summer hours on Fridays?"),
    P("deleted", "Gym membership", "The company pays {n} euros a month towards a gym membership.", 38, None, "How much does the company pay towards my gym membership?", "How many euros a month do I get for the gym?"),
    P("deleted", "Lunch allowance", "Employees get a lunch allowance of {n} euros per office day.", 11, None, "How much is the lunch allowance per office day?", "How many euros do I get for lunch at the office?"),
    P("deleted", "Bicycle scheme", "The bicycle scheme covers {n} percent of the price of a bike.", 65, None, "What percentage of a new bike does the bicycle scheme cover?", "I want to buy a bike through work. How much is covered, in percent?"),
    P("deleted", "Volunteering days", "Employees can take {n} paid days a year to volunteer.", 6, None, "How many paid volunteering days do I get each year?", "I'd like to volunteer for a charity. How many paid days can I take?"),
    P("deleted", "Home office grant", "New employees receive a home office grant of {n} euros.", 400, None, "How much is the home office grant?", "I just joined. How many euros do I get to set up my home office?"),
    P("deleted", "Language classes", "The company pays for {n} hours of language classes a year.", 24, None, "How many hours of language classes does the company pay for?", "I want to learn French through work. How many hours are paid for?"),
    P("deleted", "Relocation support", "Relocating employees get up to {n} nights in a hotel.", 17, None, "How many hotel nights do I get when I relocate?", "I'm moving cities for this job. How many nights in a hotel are covered?"),
    # unchanged
    P("unchanged", "Sick leave note", "A doctor's note is needed after {n} days of sickness.", 5, 5, "After how many sick days do I need a doctor's note?", "I've been ill for a while. When is a doctor's note required, in days?"),
    P("unchanged", "Screen lock", "Computers lock after {n} minutes without activity.", 7, 7, "After how many minutes does my computer lock?", "How long can my screen be idle before it locks, in minutes?"),
    P("unchanged", "Train travel", "First class train tickets are allowed for trips longer than {n} hours.", 6, 6, "How long must a train trip be before I can book first class?", "From how many hours of travel can I take first class on the train?"),
    P("unchanged", "Invoice payment", "Supplier invoices are paid within {n} days.", 33, 33, "Within how many days do we pay supplier invoices?", "A supplier asks when they'll be paid. How many days does it take?"),
    P("unchanged", "Desk booking", "Desks can be reserved {n} days ahead.", 18, 18, "How many days ahead can I reserve a desk?", "How early can I book a desk, in days?"),
    P("unchanged", "Probation period", "The probation period lasts {n} months.", 4, 4, "How many months is the probation period?", "I'm new here. How long is my probation, in months?"),
    P("unchanged", "Incident reports", "Security incidents must be reported within {n} hours.", 8, 8, "Within how many hours must I report a security incident?", "I think I clicked a bad link. How many hours do I have to report it?"),
    P("unchanged", "Phone allowance", "The company pays {n} euros a month for a work phone plan.", 22, 22, "How much does the company pay for my phone plan each month?", "What is the monthly phone allowance in euros?"),
    P("unchanged", "Team events", "Each team can spend {n} euros per person on events every quarter.", 55, 55, "How much can a team spend per person on events each quarter?", "I'm planning a team dinner. What's the quarterly budget per person?"),
    P("unchanged", "Archive storage", "Closed projects are archived after {n} weeks.", 13, 13, "After how many weeks are closed projects archived?", "When does a finished project move to the archive, in weeks?"),
]


def sections(p: Policy, after: bool) -> list[str] | None:
    """The document as a list of sections. None means it no longer exists."""
    if after and p.new is None:
        return None
    t = p.title.lower()
    rule = p.rule.format(n=p.new if after else p.old)
    intro = f"This page explains how {t} work at {COMPANY}. It applies to all offices."
    ask = f"Questions about {t} go to the people team. They reply within one working day."
    if p.kind == "shortened" and not after:
        return [intro,
                f"Why we have rules on {t}: they keep things fair and predictable for everyone.",
                f"Who looks after {t}: the people team owns this page and checks it once a year.",
                f"How to start: open the staff portal, search for {t} and fill in the form.",
                rule]
    if p.kind == "shortened":
        return [intro, rule]
    return [intro, rule, ask]


def documents(after: bool) -> dict[str, dict]:
    day = "2026-12-01" if after else "2025-03-10"
    out = {}
    for p in POLICIES:
        s = sections(p, after)
        if s is not None:
            out[p.id] = {"title": p.title, "sections": s, "updated": day if p.kind != "unchanged" else "2025-03-10"}
    return out
